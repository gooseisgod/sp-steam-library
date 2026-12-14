"""
Создание локальной базы данных Steam Library (SQLite, 3НФ).

Запуск вручную:
    python init_db.py

При первом запуске приложения база создаётся автоматически из main.py.
"""
import os
import sqlite3

import config

# Жанры, которые полезно иметь сразу — администратор может добавлять свои.
DEFAULT_GENRES = [
    'Экшены',
    'Приключения',
    'Ролевые игры',
    'Стратегии',
    'Симуляторы',
    'Инди',
    'Гонки',
    'Спорт',
    'Казуальные игры',
    'Массовые многопользовательские игры',
]


SCHEMA = """
CREATE TABLE roles (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    codeword_hash TEXT,
    role_id       INTEGER NOT NULL,
    last_login    TEXT,
    FOREIGN KEY (role_id) REFERENCES roles(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE developers (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE publishers (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE genres (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE games (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    steam_appid       INTEGER UNIQUE,
    title             TEXT NOT NULL,
    current_price     REAL CHECK (current_price IS NULL OR current_price >= 0),
    historical_low    REAL CHECK (historical_low IS NULL OR historical_low >= 0),
    release_date      TEXT,
    release_date_raw  TEXT,
    developer_id      INTEGER NOT NULL,
    publisher_id      INTEGER NOT NULL,
    header_image      TEXT,
    short_description TEXT,
    created_at        TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (developer_id) REFERENCES developers(id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (publisher_id) REFERENCES publishers(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE game_genres (
    game_id  INTEGER NOT NULL,
    genre_id INTEGER NOT NULL,
    PRIMARY KEY (game_id, genre_id),
    FOREIGN KEY (game_id) REFERENCES games(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (genre_id) REFERENCES genres(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE user_games (
    user_id  INTEGER NOT NULL,
    game_id  INTEGER NOT NULL,
    added_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    PRIMARY KEY (user_id, game_id),
    FOREIGN KEY (user_id) REFERENCES users(id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (game_id) REFERENCES games(id)
        ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_games_title ON games(title);
CREATE INDEX idx_games_appid ON games(steam_appid);
CREATE INDEX idx_games_developer ON games(developer_id);
CREATE INDEX idx_games_publisher ON games(publisher_id);
CREATE INDEX idx_games_release ON games(release_date);
CREATE INDEX idx_game_genres_genre ON game_genres(genre_id);
CREATE INDEX idx_user_games_user ON user_games(user_id);
CREATE INDEX idx_user_games_game ON user_games(game_id);
"""


def create_database(overwrite: bool = False) -> bool:
    """
    Создаёт файл БД и все таблицы.

    overwrite=False — если база уже существует, ничего не делает.
    overwrite=True  — удаляет старый файл и создаёт базу заново.
    """
    if os.path.exists(config.DB_PATH):
        if not overwrite:
            return False
        os.remove(config.DB_PATH)

    conn = sqlite3.connect(config.DB_PATH)
    try:
        conn.execute('PRAGMA foreign_keys = ON')
        conn.executescript(SCHEMA)

        conn.executemany(
            'INSERT INTO roles (name) VALUES (?)',
            [('Пользователь',), ('Администратор',)],
        )
        conn.executemany(
            'INSERT INTO genres (name) VALUES (?)',
            [(name,) for name in DEFAULT_GENRES],
        )
        conn.commit()
    finally:
        conn.close()

    return True


if __name__ == '__main__':
    created = create_database(overwrite=True)
    print(f'База данных создана: {config.DB_PATH}')
    print('Таблиц: 8 (roles, users, developers, publishers, genres, '
          'games, game_genres, user_games).')
    print('Администратор по умолчанию создаётся при запуске приложения: '
          'goose / goose.')
