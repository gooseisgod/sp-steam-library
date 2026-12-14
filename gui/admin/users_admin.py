"""Управление пользователями (только для администратора)."""
import sqlite3

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import db
from gui.utils import make_table


class UsersAdmin(QWidget):
    """Список пользователей, смена роли и удаление."""

    users_changed = pyqtSignal()

    def __init__(self, current_user_id, parent=None):
        super().__init__(parent)
        self.current_user_id = current_user_id

        outer = QVBoxLayout()
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setSpacing(10)

        top = QHBoxLayout()
        top.setSpacing(8)

        title = QLabel('Управление пользователями')
        title.setFont(QFont('Segoe UI', 15, QFont.Bold))
        title.setObjectName('SectionTitle')
        top.addWidget(title)
        top.addStretch()

        role_btn = QPushButton('🔑 Сменить роль')
        role_btn.setProperty('secondary', True)
        role_btn.setMinimumHeight(38)
        role_btn.clicked.connect(self._change_role)
        top.addWidget(role_btn)

        delete_btn = QPushButton('✖ Удалить')
        delete_btn.setProperty('danger', True)
        delete_btn.setMinimumHeight(38)
        delete_btn.clicked.connect(self._delete_user)
        top.addWidget(delete_btn)

        refresh_btn = QPushButton('⟳ Обновить')
        refresh_btn.setProperty('secondary', True)
        refresh_btn.setMinimumHeight(38)
        refresh_btn.clicked.connect(self._load)
        top.addWidget(refresh_btn)

        outer.addLayout(top)

        self.table = make_table(['ID', 'Логин', 'Роль', 'Последний вход'])
        self.table.doubleClicked.connect(self._change_role)
        outer.addWidget(self.table, stretch=1)

        self.counter = QLabel('')
        self.counter.setObjectName('Muted')
        outer.addWidget(self.counter)

        self.setLayout(outer)
        self._load()

    def _load(self, *_args):
        try:
            rows = db.list_users()
        except sqlite3.Error as exc:
            QMessageBox.critical(
                self, 'Ошибка базы данных',
                f'Не удалось загрузить пользователей:\n{exc}'
            )
            return

        self.table.setRowCount(len(rows))
        for row, user in enumerate(rows):
            id_item = QTableWidgetItem(str(user['id']))
            id_item.setData(Qt.UserRole, user['id'])
            self.table.setItem(row, 0, id_item)
            self.table.setItem(row, 1, QTableWidgetItem(user['username']))
            self.table.setItem(row, 2, QTableWidgetItem(user['role']))
            self.table.setItem(row, 3, QTableWidgetItem(user['last_login']))
        self.counter.setText(f'Всего пользователей: {len(rows)}')

    def _selected(self):
        row = self.table.currentRow()
        if row < 0:
            return None, None
        item_id = self.table.item(row, 0)
        item_name = self.table.item(row, 1)
        if item_id is None or item_name is None:
            return None, None
        return item_id.data(Qt.UserRole), item_name.text()

    def _change_role(self):
        user_id, username = self._selected()
        if user_id is None:
            QMessageBox.warning(self, 'Ошибка', 'Выберите пользователя.')
            return
        if user_id == self.current_user_id:
            QMessageBox.warning(
                self, 'Ошибка',
                'Нельзя менять роль самому себе из этой панели.'
            )
            return

        role, ok = QInputDialog.getItem(
            self, 'Смена роли',
            f'Новая роль для «{username}»:',
            ['Пользователь', 'Администратор'],
            editable=False,
        )
        if not ok:
            return

        try:
            db.set_user_role(user_id, 2 if role == 'Администратор' else 1)
        except ValueError as exc:
            QMessageBox.warning(self, 'Ошибка', str(exc))
            return
        except sqlite3.Error as exc:
            QMessageBox.critical(self, 'Ошибка базы данных', str(exc))
            return

        self._load()
        self.users_changed.emit()

    def _delete_user(self):
        user_id, username = self._selected()
        if user_id is None:
            QMessageBox.warning(self, 'Ошибка', 'Выберите пользователя.')
            return
        if user_id == self.current_user_id:
            QMessageBox.warning(self, 'Ошибка', 'Нельзя удалить самого себя.')
            return

        answer = QMessageBox.question(
            self, 'Удаление пользователя',
            f'Удалить пользователя «{username}»?\n\n'
            'Его личная библиотека будет удалена.',
            QMessageBox.Yes | QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return

        try:
            db.delete_user(user_id)
        except ValueError as exc:
            QMessageBox.warning(self, 'Ошибка', str(exc))
            return
        except sqlite3.Error as exc:
            QMessageBox.critical(
                self, 'Ошибка удаления', f'Не удалось удалить:\n{exc}'
            )
            return

        self._load()
        self.users_changed.emit()
