"""
Работа с локальной базой данных SQLite.

Все SQL-запросы собраны здесь. Операции изменения данных выполняются
в транзакциях (with conn), чтобы обеспечить атомарность CRUD.
"""
import hashlib
import logging
import os
import sqlite3
from datetime import datetime

import config

logger = logging.getLogger(__name__)

REFERENCE_TABLES = {
    'developers': 'разработчик',
    'publishers': 'издатель',
    'genres': 'жанр',
}


# =========================================================
# СОЕДИНЕНИЕ И БАЗОВЫЕ ЗАПРОСЫ
# =========================================================

def get_connection() -> sqlite3.Connection:
    """Возвращает соединение с включёнными внешними ключами."""
    conn = sqlite3.connect(config.DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def execute_query(query: str, params: tuple = ()) -> list:
    """Выполняет SELECT и возвращает список строк sqlite3.Row."""
    conn = get_connection()
    try:
        return conn.execute(query, params).fetchall()
    finally:
        conn.close()


def execute_one(query: str, params: tuple = ()):
    """Выполняет SELECT и возвращает одну строку или None."""
    rows = execute_query(query, params)
    return rows[0] if rows else None


def check_database() -> tuple:
    """
    Проверяет целостность базы и наличие нужных таблиц.
    Возвращает (True, None) или (False, текст ошибки).
    """
    try:
        conn = get_connection()
        try:
            result = conn.execute('PRAGMA integrity_check').fetchone()
            if not result or result[0] != 'ok':
                return False, 'Проверка целостности SQLite не пройдена.'
            conn.execute('SELECT 1 FROM games LIMIT 1')
            conn.execute('SELECT 1 FROM users LIMIT 1')
            return True, None
        finally:
            conn.close()
    except sqlite3.DatabaseError as exc:
        return False, str(exc)


def move_corrupt_database() -> str:
    """Переименовывает повреждённый файл БД, чтобы можно было создать новый."""
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    base, ext = os.path.splitext(config.DB_PATH)
    target = f'{base}.corrupt-{stamp}{ext or ".db"}'
    if os.path.exists(config.DB_PATH):
        os.replace(config.DB_PATH, target)
    for suffix in ('-wal', '-shm'):
        path = config.DB_PATH + suffix
        if os.path.exists(path):
            try:
                os.remove(path)
            except OSError:
                pass
    return target


# =========================================================
# ПОЛЬЗОВАТЕЛИ И РОЛИ
# =========================================================

def _hash(value: str) -> str:
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def create_user(username: str, password: str, codeword: str = None,
                role_id: int = 1) -> bool:
    """
    Регистрирует пользователя.
    role_id=1 — Пользователь, role_id=2 — Администратор.
    Возвращает False, если логин уже занят.
    """
    username = (username or '').strip()
    if not username or not password:
        return False

    conn = get_connection()
    try:
        with conn:
            conn.execute(
                'INSERT INTO users (username, password_hash, codeword_hash, role_id) '
                'VALUES (?, ?, ?, ?)',
                (
                    username,
                    _hash(password),
                    _hash(codeword) if codeword else None,
                    role_id,
                ),
            )
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def verify_user(username: str, password: str):
    """Проверяет логин и пароль. Возвращает dict или None."""
    username = (username or '').strip()
    row = execute_one(
        """
        SELECT u.id, u.username, r.name AS role
        FROM users u
        JOIN roles r ON r.id = u.role_id
        WHERE u.username = ? AND u.password_hash = ?
        """,
        (username, _hash(password)),
    )
    if row is None:
        return None

    conn = get_connection()
    try:
        with conn:
            conn.execute(
                "UPDATE users SET last_login = datetime('now', 'localtime') "
                "WHERE id = ?",
                (row['id'],),
            )
    finally:
        conn.close()

    return {'id': row['id'], 'username': row['username'], 'role': row['role']}


def ensure_default_admin():
    """Создаёт администратора goose/goose, если пользователей ещё нет."""
    if execute_one('SELECT id FROM users LIMIT 1'):
        return False
    created = create_user('goose', 'goose', 'goose', role_id=2)
    if created:
        logger.info('Создан администратор по умолчанию goose/goose')
    return created


def list_users() -> list:
    return execute_query(
        """
        SELECT u.id, u.username, r.name AS role,
               COALESCE(u.last_login, '—') AS last_login
        FROM users u
        JOIN roles r ON r.id = u.role_id
        ORDER BY u.id
        """
    )


def count_admins() -> int:
    row = execute_one(
        'SELECT COUNT(*) AS cnt FROM users WHERE role_id = 2'
    )
    return int(row['cnt']) if row else 0


def set_user_role(user_id: int, role_id: int):
    """Меняет роль пользователя. Не даёт убрать последнего администратора."""
    if role_id not in (1, 2):
        raise ValueError('Неизвестная роль.')

    user = execute_one('SELECT role_id FROM users WHERE id = ?', (user_id,))
    if user is None:
        raise ValueError('Пользователь не найден.')
    if user['role_id'] == 2 and role_id == 1 and count_admins() <= 1:
        raise ValueError('Нельзя убрать роль у последнего администратора.')

    conn = get_connection()
    try:
        with conn:
            conn.execute(
                'UPDATE users SET role_id = ? WHERE id = ?',
                (role_id, user_id),
            )
    finally:
        conn.close()


def delete_user(user_id: int):
    """Удаляет пользователя. Не даёт удалить последнего администратора."""
    user = execute_one('SELECT role_id FROM users WHERE id = ?', (user_id,))
    if user is None:
        raise ValueError('Пользователь не найден.')
    if user['role_id'] == 2 and count_admins() <= 1:
        raise ValueError('Нельзя удалить последнего администратора.')

    conn = get_connection()
    try:
        with conn:
            conn.execute('DELETE FROM users WHERE id = ?', (user_id,))
    finally:
        conn.close()


def verify_codeword(username: str, codeword: str) -> bool:
    row = execute_one(
        'SELECT id FROM users WHERE username = ? AND codeword_hash = ?',
        ((username or '').strip(), _hash(codeword or '')),
    )
    return row is not None


def set_new_password(username: str, new_password: str) -> bool:
    conn = get_connection()
    try:
        with conn:
            cur = conn.execute(
                'UPDATE users SET password_hash = ? WHERE username = ?',
                (_hash(new_password), (username or '').strip()),
            )
        return cur.rowcount > 0
    finally:
        conn.close()


def change_password(user_id: int, old_password: str, new_password: str) -> bool:
    row = execute_one(
        'SELECT id FROM users WHERE id = ? AND password_hash = ?',
        (user_id, _hash(old_password)),
    )
    if row is None:
        return False

    conn = get_connection()
    try:
        with conn:
            conn.execute(
                'UPDATE users SET password_hash = ? WHERE id = ?',
                (_hash(new_password), user_id),
            )
        return True
    finally:
        conn.close()


# =========================================================
# СПРАВОЧНИКИ: РАЗРАБОТЧИКИ, ИЗДАТЕЛИ, ЖАНРЫ
# =========================================================

def _check_ref_table(table: str):
    if table not in REFERENCE_TABLES:
        raise ValueError(f'Неизвестный справочник: {table}')


def _ref_usage(conn: sqlite3.Connection, table: str, ref_id: int) -> int:
    if table == 'developers':
        row = conn.execute(
            'SELECT COUNT(*) AS cnt FROM games WHERE developer_id = ?',
            (ref_id,),
        ).fetchone()
    elif table == 'publishers':
        row = conn.execute(
            'SELECT COUNT(*) AS cnt FROM games WHERE publisher_id = ?',
            (ref_id,),
        ).fetchone()
    else:
        row = conn.execute(
            'SELECT COUNT(*) AS cnt FROM game_genres WHERE genre_id = ?',
            (ref_id,),
        ).fetchone()
    return int(row['cnt']) if row else 0


def list_references(table: str) -> list:
    """Возвращает список справочника с количеством использований."""
    _check_ref_table(table)
    if table == 'developers':
        query = """
            SELECT d.id, d.name, COUNT(g.id) AS usage_count
            FROM developers d
            LEFT JOIN games g ON g.developer_id = d.id
            GROUP BY d.id
            ORDER BY d.name
        """
    elif table == 'publishers':
        query = """
            SELECT p.id, p.name, COUNT(g.id) AS usage_count
            FROM publishers p
            LEFT JOIN games g ON g.publisher_id = p.id
            GROUP BY p.id
            ORDER BY p.name
        """
    else:
        query = """
            SELECT ge.id, ge.name, COUNT(gg.game_id) AS usage_count
            FROM genres ge
            LEFT JOIN game_genres gg ON gg.genre_id = ge.id
            GROUP BY ge.id
            ORDER BY ge.name
        """
    return execute_query(query)


def add_reference(table: str, name: str) -> int:
    """Добавляет значение в справочник и возвращает его id."""
    _check_ref_table(table)
    name = (name or '').strip()
    if not name:
        raise ValueError('Название не может быть пустым.')

    conn = get_connection()
    try:
        with conn:
            try:
                cur = conn.execute(
                    f'INSERT INTO {table} (name) VALUES (?)',
                    (name,),
                )
            except sqlite3.IntegrityError:
                raise ValueError('Такое значение уже существует.')
        return cur.lastrowid
    finally:
        conn.close()


def rename_reference(table: str, ref_id: int, name: str):
    _check_ref_table(table)
    name = (name or '').strip()
    if not name:
        raise ValueError('Название не может быть пустым.')

    conn = get_connection()
    try:
        with conn:
            try:
                cur = conn.execute(
                    f'UPDATE {table} SET name = ? WHERE id = ?',
                    (name, ref_id),
                )
            except sqlite3.IntegrityError:
                raise ValueError('Такое значение уже существует.')
        if cur.rowcount == 0:
            raise ValueError('Запись не найдена.')
    finally:
        conn.close()


def delete_reference(table: str, ref_id: int):
    """Удаляет значение справочника, если оно не используется."""
    _check_ref_table(table)
    conn = get_connection()
    try:
        used = _ref_usage(conn, table, ref_id)
        if used:
            label = REFERENCE_TABLES[table]
            raise ValueError(
                f'Нельзя удалить {label}: он используется в {used} запис(ях).'
            )
        with conn:
            cur = conn.execute(f'DELETE FROM {table} WHERE id = ?', (ref_id,))
        if cur.rowcount == 0:
            raise ValueError('Запись не найдена.')
    finally:
        conn.close()


def _get_or_create_ref(conn: sqlite3.Connection, table: str, name: str) -> int:
    _check_ref_table(table)
    name = (name or '').strip()
    if not name:
        name = 'Неизвестно'
    row = conn.execute(
        f'SELECT id FROM {table} WHERE name = ?', (name,)
    ).fetchone()
    if row:
        return row['id']
    cur = conn.execute(f'INSERT INTO {table} (name) VALUES (?)', (name,))
    return cur.lastrowid


def get_genres() -> list:
    return execute_query('SELECT id, name FROM genres ORDER BY name')


def get_developers() -> list:
    return execute_query('SELECT id, name FROM developers ORDER BY name')


def get_publishers() -> list:
    return execute_query('SELECT id, name FROM publishers ORDER BY name')


# =========================================================
# ИГРЫ: СОХРАНЕНИЕ ИЗ API И РУЧНОЕ РЕДАКТИРОВАНИЕ
# =========================================================

def _replace_genres(conn: sqlite3.Connection, game_id: int, genres: list):
    conn.execute('DELETE FROM game_genres WHERE game_id = ?', (game_id,))
    seen = set()
    for genre_name in (genres or [])[:3]:
        genre_name = (genre_name or '').strip()
        if not genre_name or genre_name.casefold() in seen:
            continue
        seen.add(genre_name.casefold())
        genre_id = _get_or_create_ref(conn, 'genres', genre_name)
        conn.execute(
            'INSERT OR IGNORE INTO game_genres (game_id, genre_id) VALUES (?, ?)',
            (game_id, genre_id),
        )


def _save_api_game(conn: sqlite3.Connection, details: dict) -> int:
    developer_id = _get_or_create_ref(
        conn, 'developers',
        (details.get('developers') or ['Неизвестный разработчик'])[0],
    )
    publisher_id = _get_or_create_ref(
        conn, 'publishers',
        (details.get('publishers') or ['Неизвестный издатель'])[0],
    )

    appid = details.get('appid')
    title = (details.get('title') or '').strip() or 'Без названия'
    values = (
        title,
        details.get('current_price'),
        details.get('historical_low'),
        details.get('release_date'),
        details.get('release_date_raw'),
        developer_id,
        publisher_id,
        details.get('header_image'),
        details.get('short_description'),
    )

    row = None
    if appid is not None:
        row = conn.execute(
            'SELECT id FROM games WHERE steam_appid = ?', (appid,)
        ).fetchone()

    if row:
        game_id = row['id']
        conn.execute(
            """
            UPDATE games
            SET title = ?, current_price = ?, historical_low = ?,
                release_date = ?, release_date_raw = ?, developer_id = ?,
                publisher_id = ?, header_image = ?, short_description = ?
            WHERE id = ?
            """,
            values + (game_id,),
        )
    else:
        cur = conn.execute(
            """
            INSERT INTO games (
                steam_appid, title, current_price, historical_low,
                release_date, release_date_raw, developer_id, publisher_id,
                header_image, short_description
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (appid,) + values,
        )
        game_id = cur.lastrowid

    _replace_genres(conn, game_id, details.get('genres') or [])
    return game_id


def add_game_to_library(user_id: int, details: dict) -> tuple:
    """
    Сохраняет игру из API в общий каталог и добавляет её в избранное
    пользователя. Возвращает (game_id, добавлена_ли_сейчас).
    """
    conn = get_connection()
    try:
        with conn:
            game_id = _save_api_game(conn, details)
            exists = conn.execute(
                'SELECT 1 FROM user_games WHERE user_id = ? AND game_id = ?',
                (user_id, game_id),
            ).fetchone()
            if exists:
                return game_id, False
            conn.execute(
                'INSERT INTO user_games (user_id, game_id) VALUES (?, ?)',
                (user_id, game_id),
            )
            return game_id, True
    finally:
        conn.close()


def add_manual_game(title: str, developer: str, publisher: str,
                    release_date, current_price, historical_low,
                    genres: list, short_description: str = '') -> int:
    """Добавляет игру вручную (панель администратора)."""
    title = (title or '').strip()
    if not title:
        raise ValueError('Название игры обязательно.')

    conn = get_connection()
    try:
        with conn:
            developer_id = _get_or_create_ref(conn, 'developers', developer)
            publisher_id = _get_or_create_ref(conn, 'publishers', publisher)
            cur = conn.execute(
                """
                INSERT INTO games (
                    title, current_price, historical_low, release_date,
                    developer_id, publisher_id, short_description
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    title, current_price, historical_low, release_date,
                    developer_id, publisher_id, short_description,
                ),
            )
            game_id = cur.lastrowid
            _replace_genres(conn, game_id, genres)
        return game_id
    finally:
        conn.close()


def update_game(game_id: int, title: str, developer: str, publisher: str,
                release_date, current_price, historical_low,
                genres: list, short_description: str = '') -> bool:
    """Обновляет игру, добавленную вручную или из API."""
    title = (title or '').strip()
    if not title:
        raise ValueError('Название игры обязательно.')

    conn = get_connection()
    try:
        with conn:
            row = conn.execute(
                'SELECT id FROM games WHERE id = ?', (game_id,)
            ).fetchone()
            if row is None:
                return False

            developer_id = _get_or_create_ref(conn, 'developers', developer)
            publisher_id = _get_or_create_ref(conn, 'publishers', publisher)
            conn.execute(
                """
                UPDATE games
                SET title = ?, current_price = ?, historical_low = ?,
                    release_date = ?, release_date_raw = NULL,
                    developer_id = ?, publisher_id = ?,
                    short_description = ?
                WHERE id = ?
                """,
                (
                    title, current_price, historical_low, release_date,
                    developer_id, publisher_id, short_description, game_id,
                ),
            )
            _replace_genres(conn, game_id, genres)
        return True
    finally:
        conn.close()


def delete_game(game_id: int) -> bool:
    """Удаляет игру из каталога. Связанные записи удаляются каскадно."""
    conn = get_connection()
    try:
        with conn:
            cur = conn.execute('DELETE FROM games WHERE id = ?', (game_id,))
        return cur.rowcount > 0
    finally:
        conn.close()


def get_game(game_id: int):
    """Возвращает полную информацию об игре или None."""
    row = execute_one(
        """
        SELECT g.*, d.name AS developer, p.name AS publisher
        FROM games g
        JOIN developers d ON d.id = g.developer_id
        JOIN publishers p ON p.id = g.publisher_id
        WHERE g.id = ?
        """,
        (game_id,),
    )
    if row is None:
        return None
    result = dict(row)
    result['genres'] = [
        r['name'] for r in execute_query(
            """
            SELECT ge.name
            FROM game_genres gg
            JOIN genres ge ON ge.id = gg.genre_id
            WHERE gg.game_id = ?
            ORDER BY ge.name
            """,
            (game_id,),
        )
    ]
    return result


def get_game_by_appid(appid: int):
    row = execute_one(
        'SELECT id FROM games WHERE steam_appid = ?', (appid,)
    )
    return get_game(row['id']) if row else None


def is_in_library(user_id: int, game_id: int) -> bool:
    row = execute_one(
        'SELECT 1 FROM user_games WHERE user_id = ? AND game_id = ?',
        (user_id, game_id),
    )
    return row is not None


def remove_from_library(user_id: int, game_id: int) -> bool:
    conn = get_connection()
    try:
        with conn:
            cur = conn.execute(
                'DELETE FROM user_games WHERE user_id = ? AND game_id = ?',
                (user_id, game_id),
            )
        return cur.rowcount > 0
    finally:
        conn.close()


# =========================================================
# ВЫБОРКИ ДЛЯ ИНТЕРФЕЙСА
# =========================================================

def _rows_to_games(rows) -> list:
    result = []
    for row in rows:
        item = dict(row)
        raw_genres = item.pop('genres_text', None)
        item['genres'] = [
            g for g in (raw_genres or '').split('|') if g
        ]
        result.append(item)
    return result


def _sort_games(items: list, sort_key: str, descending: bool) -> list:
    if sort_key == 'price':
        priced = [i for i in items if i.get('current_price') is not None]
        unpriced = [i for i in items if i.get('current_price') is None]
        priced.sort(
            key=lambda i: i['current_price'], reverse=descending
        )
        return priced + unpriced

    if sort_key == 'date':
        dated = [i for i in items if i.get('release_date')]
        undated = [i for i in items if not i.get('release_date')]
        dated.sort(
            key=lambda i: i['release_date'], reverse=descending
        )
        return dated + undated

    items = sorted(
        items,
        key=lambda i: (i.get('title') or '').casefold(),
        reverse=descending,
    )
    return items


def get_library(user_id: int, sort_key: str = 'title',
                descending: bool = False, genre_id=None,
                search: str = '') -> list:
    """Возвращает избранные игры пользователя с фильтрацией и сортировкой."""
    params = [user_id]
    genre_filter = ''
    if genre_id is not None:
        genre_filter = (
            'AND EXISTS (SELECT 1 FROM game_genres x '
            'WHERE x.game_id = g.id AND x.genre_id = ?)'
        )
        params.append(genre_id)

    rows = execute_query(
        f"""
        SELECT g.id, g.steam_appid, g.title, g.current_price,
               g.historical_low, g.release_date, g.release_date_raw,
               g.header_image, g.short_description,
               d.name AS developer, p.name AS publisher,
               GROUP_CONCAT(ge.name, '|') AS genres_text
        FROM games g
        JOIN user_games ug ON ug.game_id = g.id AND ug.user_id = ?
        JOIN developers d ON d.id = g.developer_id
        JOIN publishers p ON p.id = g.publisher_id
        LEFT JOIN game_genres gg ON gg.game_id = g.id
        LEFT JOIN genres ge ON ge.id = gg.genre_id
        WHERE 1 = 1 {genre_filter}
        GROUP BY g.id
        """,
        tuple(params),
    )

    items = _rows_to_games(rows)
    needle = (search or '').strip().casefold()
    if needle:
        items = [
            i for i in items
            if needle in (i.get('title') or '').casefold()
            or needle in (i.get('developer') or '').casefold()
            or needle in (i.get('publisher') or '').casefold()
        ]
    return _sort_games(items, sort_key, descending)


def list_games_admin() -> list:
    """Все игры каталога для панели администратора."""
    rows = execute_query(
        """
        SELECT g.id, g.steam_appid, g.title, g.current_price,
               g.historical_low, g.release_date, g.release_date_raw,
               g.header_image, g.short_description,
               d.name AS developer, p.name AS publisher,
               GROUP_CONCAT(ge.name, '|') AS genres_text
        FROM games g
        JOIN developers d ON d.id = g.developer_id
        JOIN publishers p ON p.id = g.publisher_id
        LEFT JOIN game_genres gg ON gg.game_id = g.id
        LEFT JOIN genres ge ON ge.id = gg.genre_id
        GROUP BY g.id
        ORDER BY g.title COLLATE NOCASE
        """
    )
    return _rows_to_games(rows)


def get_stats(user_id=None) -> dict:
    """
    Статистика по библиотеке пользователя (user_id) или по всей базе
    (user_id=None, режим администратора). В ключе 'games' возвращается
    список игр области, по которым рассчитаны показатели.
    """
    if user_id is None:
        scope_join = ''
        params = ()
    else:
        scope_join = 'JOIN user_games ug ON ug.game_id = g.id AND ug.user_id = ?'
        params = (user_id,)

    row = execute_one(
        f"""
        SELECT COUNT(*) AS count,
               COUNT(g.current_price) AS count_with_price,
               AVG(g.current_price) AS avg_price,
               MIN(g.current_price) AS min_price,
               MAX(g.current_price) AS max_price
        FROM games g
        {scope_join}
        """,
        params,
    )

    genre_rows = execute_query(
        f"""
        SELECT ge.name, COUNT(DISTINCT g.id) AS count,
               AVG(g.current_price) AS avg_price
        FROM games g
        {scope_join}
        JOIN game_genres gg ON gg.game_id = g.id
        JOIN genres ge ON ge.id = gg.genre_id
        GROUP BY ge.id
        ORDER BY count DESC, ge.name
        """,
        params,
    )

    # Основной жанр — первый жанр, сохранённый за игрой (порядок вставки
    # в game_genres). Так же игры показывают жанры в карточке/форме.
    game_rows = execute_query(
        f"""
        SELECT g.id, g.title, p.name AS publisher, g.current_price,
               (
                   SELECT ge.name
                   FROM game_genres gg
                   JOIN genres ge ON ge.id = gg.genre_id
                   WHERE gg.game_id = g.id
                   ORDER BY gg.rowid
                   LIMIT 1
               ) AS main_genre
        FROM games g
        JOIN publishers p ON p.id = g.publisher_id
        {scope_join}
        ORDER BY g.title COLLATE NOCASE, g.id
        """,
        params,
    )

    return {
        'count': row['count'],
        'count_with_price': row['count_with_price'],
        'avg_price': row['avg_price'],
        'min_price': row['min_price'],
        'max_price': row['max_price'],
        'by_genre': [dict(r) for r in genre_rows],
        'games': [dict(r) for r in game_rows],
    }
