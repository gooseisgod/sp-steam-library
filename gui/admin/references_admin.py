"""CRUD-панель для справочников: разработчики, издатели, жанры."""
import sqlite3

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QComboBox,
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


class ReferencesAdmin(QWidget):
    """Управление справочниками."""

    references_changed = pyqtSignal()

    TABLES = [
        ('Разработчики', 'developers'),
        ('Издатели', 'publishers'),
        ('Жанры', 'genres'),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)

        outer = QVBoxLayout()
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setSpacing(10)

        top = QHBoxLayout()
        top.setSpacing(8)

        title = QLabel('Справочники')
        title.setFont(QFont('Segoe UI', 15, QFont.Bold))
        title.setObjectName('SectionTitle')
        top.addWidget(title)
        top.addSpacing(12)

        self.table_combo = QComboBox()
        self.table_combo.setMinimumHeight(38)
        self.table_combo.setMinimumWidth(190)
        for label, table in self.TABLES:
            self.table_combo.addItem(label, table)
        self.table_combo.currentIndexChanged.connect(self._load)
        top.addWidget(self.table_combo)

        top.addStretch()

        add_btn = QPushButton('+ Добавить')
        add_btn.setMinimumHeight(38)
        add_btn.clicked.connect(self._add)
        top.addWidget(add_btn)

        edit_btn = QPushButton('✎ Переименовать')
        edit_btn.setProperty('secondary', True)
        edit_btn.setMinimumHeight(38)
        edit_btn.clicked.connect(self._edit)
        top.addWidget(edit_btn)

        delete_btn = QPushButton('✖ Удалить')
        delete_btn.setProperty('danger', True)
        delete_btn.setMinimumHeight(38)
        delete_btn.clicked.connect(self._delete)
        top.addWidget(delete_btn)

        outer.addLayout(top)

        self.table = make_table(['ID', 'Название', 'Использований'])
        self.table.doubleClicked.connect(self._edit)
        outer.addWidget(self.table, stretch=1)

        self.counter = QLabel('')
        self.counter.setObjectName('Muted')
        outer.addWidget(self.counter)

        self.setLayout(outer)
        self._load()

    @property
    def current_table(self) -> str:
        return self.table_combo.currentData() or 'developers'

    def _load(self, *_args):
        try:
            rows = db.list_references(self.current_table)
        except sqlite3.Error as exc:
            QMessageBox.critical(
                self, 'Ошибка базы данных',
                f'Не удалось загрузить справочник:\n{exc}'
            )
            return

        self.table.setRowCount(len(rows))
        for row, item in enumerate(rows):
            id_item = QTableWidgetItem(str(item['id']))
            id_item.setData(Qt.UserRole, item['id'])
            self.table.setItem(row, 0, id_item)
            self.table.setItem(row, 1, QTableWidgetItem(item['name']))
            self.table.setItem(
                row, 2, QTableWidgetItem(str(item['usage_count']))
            )
        self.counter.setText(f'Всего значений: {len(rows)}')

    def _selected(self):
        row = self.table.currentRow()
        if row < 0:
            return None, None
        item_id = self.table.item(row, 0)
        item_name = self.table.item(row, 1)
        if item_id is None or item_name is None:
            return None, None
        return item_id.data(Qt.UserRole), item_name.text()

    def _add(self):
        name, ok = QInputDialog.getText(
            self, 'Новое значение', 'Введите название:'
        )
        if not ok:
            return
        try:
            db.add_reference(self.current_table, name)
        except ValueError as exc:
            QMessageBox.warning(self, 'Ошибка', str(exc))
            return
        except sqlite3.Error as exc:
            QMessageBox.critical(self, 'Ошибка базы данных', str(exc))
            return
        self._load()
        self.references_changed.emit()

    def _edit(self):
        ref_id, old_name = self._selected()
        if ref_id is None:
            QMessageBox.warning(self, 'Ошибка', 'Выберите строку в таблице.')
            return

        name, ok = QInputDialog.getText(
            self, 'Переименование', 'Новое название:', text=old_name
        )
        if not ok:
            return
        try:
            db.rename_reference(self.current_table, ref_id, name)
        except ValueError as exc:
            QMessageBox.warning(self, 'Ошибка', str(exc))
            return
        except sqlite3.Error as exc:
            QMessageBox.critical(self, 'Ошибка базы данных', str(exc))
            return
        self._load()
        self.references_changed.emit()

    def _delete(self):
        ref_id, name = self._selected()
        if ref_id is None:
            QMessageBox.warning(self, 'Ошибка', 'Выберите строку в таблице.')
            return

        answer = QMessageBox.question(
            self, 'Удаление',
            f'Удалить значение «{name}»?\n\n'
            'Если оно используется в играх, удаление будет запрещено.',
            QMessageBox.Yes | QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return

        try:
            db.delete_reference(self.current_table, ref_id)
        except ValueError as exc:
            QMessageBox.warning(self, 'Удаление невозможно', str(exc))
            return
        except sqlite3.Error as exc:
            QMessageBox.critical(
                self, 'Ошибка удаления', f'Не удалось удалить:\n{exc}'
            )
            return
        self._load()
        self.references_changed.emit()
