"""CRUD-панель администратора для игр."""
import sqlite3

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import db
from gui.admin.game_form import GameFormDialog
from gui.utils import format_date, format_price, make_table


class GamesAdmin(QWidget):
    """Под-вкладка управления каталогом игр."""

    data_changed = pyqtSignal()

    HEADERS = [
        'ID', 'Название', 'Разработчик', 'Издатель', 'Дата',
        'Текущая цена', 'Истор. минимум', 'Жанры',
    ]

    def __init__(self, parent=None):
        super().__init__(parent)

        outer = QVBoxLayout()
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setSpacing(10)

        top = QHBoxLayout()
        top.setSpacing(8)

        title = QLabel('Управление играми')
        title.setFont(QFont('Segoe UI', 15, QFont.Bold))
        title.setObjectName('SectionTitle')
        top.addWidget(title)
        top.addStretch()

        add_btn = QPushButton('+ Добавить')
        add_btn.setMinimumHeight(38)
        add_btn.clicked.connect(self._add_game)
        top.addWidget(add_btn)

        edit_btn = QPushButton('✎ Редактировать')
        edit_btn.setProperty('secondary', True)
        edit_btn.setMinimumHeight(38)
        edit_btn.clicked.connect(self._edit_game)
        top.addWidget(edit_btn)

        delete_btn = QPushButton('✖ Удалить')
        delete_btn.setProperty('danger', True)
        delete_btn.setMinimumHeight(38)
        delete_btn.clicked.connect(self._delete_game)
        top.addWidget(delete_btn)

        refresh_btn = QPushButton('⟳ Обновить')
        refresh_btn.setProperty('secondary', True)
        refresh_btn.setMinimumHeight(38)
        refresh_btn.clicked.connect(self._load)
        top.addWidget(refresh_btn)

        outer.addLayout(top)

        self.table = make_table(self.HEADERS)
        self.table.setObjectName('AdminTable')
        header = self.table.horizontalHeader()
        header.setStretchLastSection(False)
        for column in (0, 2, 3, 4, 5, 6):
            header.setSectionResizeMode(column, QHeaderView.ResizeToContents)
        # Длинные названия и жанры делят свободное место, чтобы на
        # разрешении 1024×768 таблица не требовала горизонтальной прокрутки.
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(7, QHeaderView.Stretch)
        self.table.doubleClicked.connect(self._edit_game)
        outer.addWidget(self.table, stretch=1)

        self.counter = QLabel('')
        self.counter.setObjectName('Muted')
        outer.addWidget(self.counter)

        self.setLayout(outer)
        self._load()

    # ==================================================
    # ЗАГРУЗКА
    # ==================================================

    def _load(self):
        try:
            self.games = db.list_games_admin()
        except sqlite3.Error as exc:
            QMessageBox.critical(
                self, 'Ошибка базы данных',
                f'Не удалось загрузить игры:\n{exc}'
            )
            return

        self.table.setRowCount(len(self.games))
        for row, game in enumerate(self.games):
            id_item = QTableWidgetItem(str(game['id']))
            id_item.setData(Qt.UserRole, game['id'])
            self.table.setItem(row, 0, id_item)
            self._set_text_item(row, 1, game.get('title'))
            self._set_text_item(row, 2, game.get('developer'))
            self._set_text_item(row, 3, game.get('publisher'))
            self.table.setItem(row, 4, QTableWidgetItem(
                format_date(game.get('release_date'), game.get('release_date_raw'))
            ))
            self.table.setItem(row, 5, QTableWidgetItem(
                format_price(game.get('current_price'))
            ))
            self.table.setItem(row, 6, QTableWidgetItem(
                format_price(game.get('historical_low'))
            ))
            self._set_text_item(row, 7, ', '.join(game.get('genres') or []))

        self.counter.setText(f'Всего игр в каталоге: {len(self.games)}')

    def _set_text_item(self, row: int, column: int, value):
        """Ячейка с подсказкой: длинный текст можно прочитать целиком."""
        text = value or ''
        item = QTableWidgetItem(text)
        item.setToolTip(text)
        self.table.setItem(row, column, item)

    # ==================================================
    # CRUD
    # ==================================================

    def _selected_id(self):
        row = self.table.currentRow()
        if row < 0:
            return None
        item = self.table.item(row, 0)
        return item.data(Qt.UserRole) if item else None

    def _add_game(self):
        if GameFormDialog(parent=self).exec_() == GameFormDialog.Accepted:
            self._load()
            self.data_changed.emit()

    def _edit_game(self):
        game_id = self._selected_id()
        if game_id is None:
            QMessageBox.warning(self, 'Ошибка', 'Выберите игру в таблице.')
            return
        if GameFormDialog(game_id=game_id, parent=self).exec_() == GameFormDialog.Accepted:
            self._load()
            self.data_changed.emit()

    def _delete_game(self):
        game_id = self._selected_id()
        if game_id is None:
            QMessageBox.warning(self, 'Ошибка', 'Выберите игру в таблице.')
            return

        row = self.table.currentRow()
        title = self.table.item(row, 1).text()
        answer = QMessageBox.question(
            self, 'Удаление игры',
            f'Удалить игру «{title}» из базы данных?\n\n'
            'Она исчезнет из каталога и из избранного всех пользователей. '
            'Действие нельзя отменить.',
            QMessageBox.Yes | QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return

        try:
            removed = db.delete_game(game_id)
        except sqlite3.Error as exc:
            QMessageBox.critical(
                self, 'Ошибка удаления', f'Не удалось удалить игру:\n{exc}'
            )
            return

        if not removed:
            QMessageBox.warning(
                self, 'Ошибка удаления',
                'Запись не найдена — возможно, она уже была удалена.'
            )
        self._load()
        self.data_changed.emit()
