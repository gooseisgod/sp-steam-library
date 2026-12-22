"""
Вкладка «Статистика»: количество игр, средняя/минимальная/максимальная
цена и распределение по жанрам. Администратор может смотреть как свою
библиотеку, так и всю базу. Кнопка «Экспорт в Excel» сохраняет текущие
показатели в книгу .xlsx.
"""
import logging
import os
import sqlite3
from datetime import datetime

from PyQt5.QtCore import QStandardPaths, Qt
from PyQt5.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import db
import export_xlsx
from gui.utils import format_price, make_table

logger = logging.getLogger(__name__)


class StatsTab(QWidget):
    """Статистика по локальной базе данных."""

    def __init__(self, user: dict, parent=None):
        super().__init__(parent)
        self.user = user
        self.is_admin = user.get('role') == 'Администратор'

        outer = QVBoxLayout()
        outer.setContentsMargins(16, 16, 16, 16)
        outer.setSpacing(14)

        header = QHBoxLayout()
        title = QLabel('Статистика')
        title.setObjectName('SectionTitle')
        header.addWidget(title)
        header.addStretch()

        if self.is_admin:
            header.addWidget(QLabel('Область:'))
            self.scope_combo = QComboBox()
            self.scope_combo.setMinimumHeight(38)
            self.scope_combo.setMinimumWidth(190)
            self.scope_combo.addItem('Моя библиотека', 'personal')
            self.scope_combo.addItem('Вся база', 'global')
            self.scope_combo.currentIndexChanged.connect(
                self._on_scope_changed
            )
            header.addWidget(self.scope_combo)
        else:
            self.scope_combo = None

        export_btn = QPushButton('Экспорт в Excel')
        export_btn.setProperty('secondary', True)
        export_btn.setMinimumHeight(38)
        export_btn.setToolTip(
            'Сохранить текущие показатели статистики в книгу Excel (.xlsx)'
        )
        export_btn.clicked.connect(self._export_xlsx)
        header.addWidget(export_btn)

        refresh_btn = QPushButton('⟳ Обновить')
        refresh_btn.setProperty('secondary', True)
        refresh_btn.setMinimumHeight(38)
        refresh_btn.clicked.connect(self.refresh)
        header.addWidget(refresh_btn)
        outer.addLayout(header)

        self.scope_info = QLabel('')
        self.scope_info.setObjectName('Muted')
        self.scope_info.setWordWrap(True)
        outer.addWidget(self.scope_info)

        # ---------- Карточки ----------
        cards = QGridLayout()
        cards.setSpacing(12)
        self.count_value = self._add_card(cards, 0, 0, 'Всего игр')
        self.avg_value = self._add_card(cards, 0, 1, 'Средняя цена')
        self.min_value = self._add_card(cards, 0, 2, 'Минимальная цена')
        self.max_value = self._add_card(cards, 0, 3, 'Максимальная цена')
        outer.addLayout(cards)

        self.note_label = QLabel('')
        self.note_label.setObjectName('Muted')
        outer.addWidget(self.note_label)

        # ---------- По жанрам ----------
        genre_title = QLabel('Количество игр по жанрам')
        genre_title.setObjectName('SectionTitle')
        outer.addWidget(genre_title)

        self.genre_table = make_table(['Жанр', 'Количество игр', 'Средняя цена'])
        outer.addWidget(self.genre_table, stretch=1)

        self.setLayout(outer)
        self.refresh()

    def _add_card(self, grid: QGridLayout, row: int, column: int, caption: str):
        card = QFrame()
        card.setObjectName('StatCard')
        layout = QVBoxLayout()
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(4)

        value = QLabel('—')
        value.setObjectName('StatValue')
        value.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        caption_label = QLabel(caption)
        caption_label.setObjectName('StatCaption')

        layout.addWidget(value)
        layout.addWidget(caption_label)
        card.setLayout(layout)
        grid.addWidget(card, row, column)
        return value

    def _on_scope_changed(self, _index=None):
        """Смена области статистики сразу пересчитывает показатели."""
        self.refresh()

    def _current_scope(self) -> str:
        scope = 'personal'
        if self.scope_combo is not None:
            scope = self.scope_combo.currentData() or 'personal'
        return scope

    def _default_export_path(self, scope: str) -> str:
        """Путь по умолчанию: «Документы» и имя с датой и областью."""
        folder = QStandardPaths.writableLocation(
            QStandardPaths.DocumentsLocation
        )
        if not folder or not os.path.isdir(folder):
            folder = os.path.expanduser('~')
        stamp = datetime.now().strftime('%Y-%m-%d_%H-%M')
        name = f'Статистика_SP_Steam_Library_{scope}_{stamp}.xlsx'
        return os.path.join(folder, name)

    def _export_xlsx(self):
        """Формирует книгу Excel по данным статистики на момент нажатия."""
        scope = self._current_scope()
        user_id = None if scope == 'global' else self.user['id']

        try:
            stats = db.get_stats(user_id)
        except sqlite3.Error as exc:
            QMessageBox.critical(
                self, 'Ошибка статистики',
                f'Не удалось получить статистику:\n{exc}'
            )
            return

        path, _selected_filter = QFileDialog.getSaveFileName(
            self,
            'Экспорт статистики в Excel',
            self._default_export_path(scope),
            'Книга Excel (*.xlsx)',
        )
        if not path:
            return
        if not path.lower().endswith('.xlsx'):
            path += '.xlsx'

        try:
            export_xlsx.export_stats_xlsx(path, stats, scope, self.user)
        except PermissionError:
            logger.warning('Нет доступа для записи файла: %s', path)
            QMessageBox.critical(
                self, 'Ошибка экспорта',
                'Не удалось сохранить файл:\n'
                f'{path}\n\n'
                'Файл открыт в другой программе или нет прав на запись.'
            )
            return
        except Exception as exc:  # noqa: BLE001 — показываем текст пользователю
            logger.exception('Ошибка экспорта статистики в Excel')
            QMessageBox.critical(
                self, 'Ошибка экспорта',
                f'Не удалось сохранить файл Excel:\n{exc}'
            )
            return

        logger.info('Статистика экспортирована в Excel: %s', path)
        QMessageBox.information(
            self, 'Экспорт завершён',
            f'Статистика сохранена в файл:\n{path}'
        )

    def refresh(self):
        scope = 'personal'
        if self.scope_combo is not None:
            scope = self.scope_combo.currentData() or 'personal'

        if self.is_admin and scope == 'global':
            self.scope_info.setText(
                'Показатели по всей базе: учитываются все игры каталога, '
                'включая избранное других пользователей.'
            )
        else:
            self.scope_info.setText(
                'Показатели по вашей библиотеке: учитываются только игры, '
                'добавленные вами в избранное.'
            )

        user_id = None if scope == 'global' else self.user['id']

        try:
            stats = db.get_stats(user_id)
        except sqlite3.Error as exc:
            QMessageBox.critical(
                self, 'Ошибка статистики',
                f'Не удалось получить статистику:\n{exc}'
            )
            return

        self.count_value.setText(str(stats['count']))
        self.avg_value.setText(format_price(stats['avg_price']))
        self.min_value.setText(format_price(stats['min_price']))
        self.max_value.setText(format_price(stats['max_price']))

        if stats['count'] and stats['count_with_price'] < stats['count']:
            self.note_label.setText(
                f'Цены известны для {stats["count_with_price"]} из '
                f'{stats["count"]} игр; для остальных отображается «—».'
            )
        else:
            self.note_label.setText(
                'Средняя, минимальная и максимальная цены считаются '
                'по играм, у которых указана текущая цена.'
            )

        rows = stats['by_genre']
        self.genre_table.setRowCount(len(rows))
        for row, item in enumerate(rows):
            self.genre_table.setItem(row, 0, QTableWidgetItem(item['name']))
            self.genre_table.setItem(row, 1, QTableWidgetItem(str(item['count'])))
            self.genre_table.setItem(
                row, 2, QTableWidgetItem(format_price(item['avg_price']))
            )
