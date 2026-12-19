"""
Вкладка «Моя библиотека»: персональное избранное, фильтры и сортировка
по названию, цене и дате выхода.
"""
import sqlite3

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import db
from gui.game_details_dialog import GameDetailsDialog
from gui.steam_mark import make_mark_label
from gui.utils import format_date, format_price, make_table


class LibraryTab(QWidget):
    """Личная библиотека пользователя."""

    library_changed = pyqtSignal()

    SORT_ITEMS = [
        ('Название', 'title'),
        ('Цена', 'price'),
        ('Дата выхода', 'date'),
    ]

    def __init__(self, user: dict, parent=None):
        super().__init__(parent)
        self.user = user

        outer = QVBoxLayout()
        outer.setContentsMargins(16, 16, 16, 16)
        outer.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel('Моя библиотека')
        title.setObjectName('SectionTitle')
        header.addWidget(title)
        self.count_label = QLabel('')
        self.count_label.setObjectName('CountPill')
        header.addSpacing(4)
        header.addWidget(self.count_label, 0, Qt.AlignVCenter)
        header.addStretch()

        refresh_btn = QPushButton('⟳ Обновить')
        refresh_btn.setProperty('secondary', True)
        refresh_btn.setMinimumHeight(36)
        refresh_btn.setCursor(Qt.PointingHandCursor)
        refresh_btn.clicked.connect(self.refresh)
        header.addWidget(refresh_btn)
        outer.addLayout(header)

        # ---------- Фильтры и сортировка ----------
        filter_bar = QFrame()
        filter_bar.setObjectName('FilterBar')
        filters = QHBoxLayout(filter_bar)
        filters.setContentsMargins(10, 8, 10, 8)
        filters.setSpacing(8)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Фильтр по названию, разработчику, издателю')
        self.search_input.setMinimumHeight(36)
        self.search_input.setMinimumWidth(160)
        self.search_input.textChanged.connect(self._reload)
        filters.addWidget(self.search_input, stretch=1)

        genre_label = QLabel('Жанр:')
        genre_label.setObjectName('FilterLabel')
        filters.addWidget(genre_label)
        self.genre_combo = QComboBox()
        self.genre_combo.setMinimumHeight(36)
        self.genre_combo.setMinimumWidth(150)
        self.genre_combo.setMaximumWidth(210)
        self.genre_combo.currentIndexChanged.connect(self._reload)
        filters.addWidget(self.genre_combo)

        sort_label = QLabel('Сортировка:')
        sort_label.setObjectName('FilterLabel')
        filters.addWidget(sort_label)
        self.sort_combo = QComboBox()
        self.sort_combo.setMinimumHeight(36)
        self.sort_combo.setMinimumWidth(140)
        for label, key in self.SORT_ITEMS:
            self.sort_combo.addItem(label, key)
        self.sort_combo.currentIndexChanged.connect(self._reload)
        filters.addWidget(self.sort_combo)

        self.order_combo = QComboBox()
        self.order_combo.setMinimumHeight(36)
        self.order_combo.setMinimumWidth(160)
        self.order_combo.addItem('По возрастанию', False)
        self.order_combo.addItem('По убыванию', True)
        self.order_combo.currentIndexChanged.connect(self._reload)
        filters.addWidget(self.order_combo)

        reset_btn = QPushButton('Сбросить')
        reset_btn.setProperty('secondary', True)
        reset_btn.setMinimumHeight(36)
        reset_btn.setCursor(Qt.PointingHandCursor)
        reset_btn.clicked.connect(self._reset_filters)
        filters.addWidget(reset_btn)

        outer.addWidget(filter_bar)

        # ---------- Таблица или пустое состояние ----------
        self.table = make_table([
            'Название', 'Разработчик', 'Издатель', 'Дата выхода',
            'Цена', 'Истор. минимум', 'Жанры',
        ])
        self.table.setObjectName('LibraryTable')
        lib_header = self.table.horizontalHeader()
        lib_header.setStretchLastSection(False)
        lib_header.setSectionResizeMode(0, QHeaderView.Stretch)
        for column in range(1, 6):
            lib_header.setSectionResizeMode(
                column, QHeaderView.ResizeToContents
            )
        # Название и жанры делят свободное место: на 1024×768 названию
        # достаётся больше ширины, а длинные жанры видны в подсказке.
        lib_header.setSectionResizeMode(6, QHeaderView.Stretch)
        self.table.doubleClicked.connect(self._open_details)
        self.table.horizontalHeader().setSectionsClickable(True)
        self.table.horizontalHeader().sectionClicked.connect(self._on_header_clicked)

        self.table_stack = QStackedWidget()
        self.table_stack.addWidget(self.table)

        empty_page = QFrame()
        empty_page.setObjectName('EmptyState')
        empty_layout = QVBoxLayout()
        empty_layout.setAlignment(Qt.AlignCenter)
        empty_layout.setSpacing(10)
        empty_layout.setContentsMargins(30, 30, 30, 30)
        empty_mark = make_mark_label(72, '#C6D4DF', '#66C0F4')
        empty_layout.addWidget(empty_mark, 0, Qt.AlignHCenter)
        self.empty_title = QLabel('В библиотеке пока пусто')
        self.empty_title.setObjectName('EmptyTitle')
        self.empty_title.setAlignment(Qt.AlignCenter)
        empty_layout.addWidget(self.empty_title)
        self.empty_hint = QLabel(
            'Найдите игру на вкладке «Поиск» и нажмите '
            '«Добавить в избранное».'
        )
        self.empty_hint.setObjectName('EmptyHint')
        self.empty_hint.setAlignment(Qt.AlignCenter)
        self.empty_hint.setWordWrap(True)
        self.empty_hint.setMaximumWidth(430)
        empty_layout.addWidget(self.empty_hint)
        empty_page.setLayout(empty_layout)
        self.table_stack.addWidget(empty_page)

        outer.addWidget(self.table_stack, stretch=1)

        bottom = QHBoxLayout()
        self.status_label = QLabel('')
        self.status_label.setObjectName('Muted')
        bottom.addWidget(self.status_label)
        bottom.addStretch()

        self.remove_btn = QPushButton('Удалить из избранного')
        self.remove_btn.setProperty('danger', True)
        self.remove_btn.setMinimumHeight(36)
        self.remove_btn.setEnabled(False)
        self.remove_btn.clicked.connect(self._remove_selected)
        bottom.addWidget(self.remove_btn)
        outer.addLayout(bottom)

        self.setLayout(outer)
        self.refresh()

    # ==================================================
    # ЗАГРУЗКА И ФИЛЬТРЫ
    # ==================================================

    def refresh(self):
        """Обновляет список жанров и перечитывает библиотеку."""
        self._reload_genres()
        self._reload()

    def _reload_genres(self):
        current = self.genre_combo.currentData()
        self.genre_combo.blockSignals(True)
        self.genre_combo.clear()
        self.genre_combo.addItem('Все жанры', None)
        for genre in db.get_genres():
            self.genre_combo.addItem(genre['name'], genre['id'])

        index = self.genre_combo.findData(current)
        self.genre_combo.setCurrentIndex(index if index >= 0 else 0)
        self.genre_combo.blockSignals(False)

    def _reload(self):
        sort_key = self.sort_combo.currentData() or 'title'
        descending = bool(self.order_combo.currentData())
        genre_id = self.genre_combo.currentData()
        search = self.search_input.text()

        try:
            games = db.get_library(
                self.user['id'],
                sort_key=sort_key,
                descending=descending,
                genre_id=genre_id,
                search=search,
            )
        except sqlite3.Error as exc:
            QMessageBox.critical(
                self, 'Ошибка базы данных',
                f'Не удалось загрузить библиотеку:\n{exc}'
            )
            return

        self._render(games)
        self.count_label.setText(f'Записей: {len(games)}')
        self.remove_btn.setEnabled(bool(games))

    def _render(self, games: list):
        self.table.setRowCount(len(games))
        for row, game in enumerate(games):
            title = game.get('title') or ''
            title_item = QTableWidgetItem(title)
            title_item.setData(Qt.UserRole, game['id'])
            title_item.setToolTip(title)
            self.table.setItem(row, 0, title_item)
            self.table.setItem(row, 1, QTableWidgetItem(game.get('developer') or ''))
            self.table.setItem(row, 2, QTableWidgetItem(game.get('publisher') or ''))
            self.table.setItem(row, 3, QTableWidgetItem(
                format_date(game.get('release_date'), game.get('release_date_raw'))
            ))
            self.table.setItem(row, 4, QTableWidgetItem(
                format_price(game.get('current_price'))
            ))
            self.table.setItem(row, 5, QTableWidgetItem(
                format_price(game.get('historical_low'))
            ))
            genres = ', '.join(game.get('genres') or [])
            genres_item = QTableWidgetItem(genres)
            genres_item.setToolTip(genres)
            self.table.setItem(row, 6, genres_item)

        has_filters = bool(
            self.search_input.text().strip()
            or self.genre_combo.currentData() is not None
        )
        if not games:
            if has_filters:
                self.empty_title.setText('Ничего не найдено')
                self.empty_hint.setText(
                    'По выбранным условиям игр нет. Измените фильтр '
                    'или нажмите «Сбросить».'
                )
                self.status_label.setText(
                    'По выбранным фильтрам ничего не найдено.'
                )
            else:
                self.empty_title.setText('В библиотеке пока пусто')
                self.empty_hint.setText(
                    'Найдите игру на вкладке «Поиск» и нажмите '
                    '«Добавить в избранное».'
                )
                self.status_label.setText(
                    'Библиотека пуста. Добавьте первую игру из поиска.'
                )
            self.table_stack.setCurrentIndex(1)
        else:
            self.table_stack.setCurrentIndex(0)
            self.status_label.setText(
                'Двойной щелчок по строке открывает подробную карточку.'
            )

    def _reset_filters(self):
        self.search_input.clear()
        self.genre_combo.setCurrentIndex(0)
        self.sort_combo.setCurrentIndex(0)
        self.order_combo.setCurrentIndex(0)
        self._reload()

    # ==================================================
    # СОРТИРОВКА ПО ЗАГОЛОВКУ
    # ==================================================

    def _on_header_clicked(self, column: int):
        mapping = {0: 'title', 4: 'price', 3: 'date'}
        key = mapping.get(column)
        if key is None:
            return

        current_key = self.sort_combo.currentData()
        if current_key == key:
            index = 1 - self.order_combo.currentIndex()
            self.order_combo.setCurrentIndex(index)
        else:
            index = self.sort_combo.findData(key)
            if index >= 0:
                self.sort_combo.setCurrentIndex(index)
            self.order_combo.setCurrentIndex(0)
        self._reload()

    # ==================================================
    # ДЕЙСТВИЯ
    # ==================================================

    def _selected_game_id(self):
        row = self.table.currentRow()
        if row < 0:
            return None
        item = self.table.item(row, 0)
        return item.data(Qt.UserRole) if item else None

    def _open_details(self):
        game_id = self._selected_game_id()
        if game_id is None:
            return
        game = db.get_game(game_id)
        if game is None:
            QMessageBox.warning(self, 'Ошибка', 'Запись не найдена в базе данных.')
            return
        GameDetailsDialog(game, self).exec_()

    def _remove_selected(self):
        game_id = self._selected_game_id()
        if game_id is None:
            QMessageBox.warning(self, 'Удаление', 'Выберите игру в таблице.')
            return

        row = self.table.currentRow()
        title = self.table.item(row, 0).text()
        answer = QMessageBox.question(
            self,
            'Удаление из избранного',
            f'Удалить «{title}» из вашей библиотеки?\n\n'
            'Игра останется в общем каталоге и её можно будет добавить снова.',
            QMessageBox.Yes | QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return

        try:
            removed = db.remove_from_library(self.user['id'], game_id)
        except sqlite3.Error as exc:
            QMessageBox.critical(
                self, 'Ошибка удаления', f'Не удалось удалить запись:\n{exc}'
            )
            return

        if not removed:
            QMessageBox.warning(
                self, 'Ошибка удаления',
                'Запись не найдена — возможно, она уже была удалена.'
            )
        self._reload()
        self.library_changed.emit()
