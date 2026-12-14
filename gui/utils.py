"""Небольшие общие помощники для интерфейса."""
from datetime import datetime

from PyQt5.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QLabel,
    QTableWidget,
)

import currency


def format_price(value) -> str:
    """Форматирует цену (в рублях) в выбранной пользователем валюте."""
    return currency.format_price(value)


def format_usd(value) -> str:
    if value is None:
        return '—'
    return f'{float(value):.2f} $'


def format_date(iso_date, raw_text: str = '') -> str:
    """ISO-дата -> дд.мм.гггг; если даты нет — исходный текст или «—»."""
    if iso_date:
        try:
            return datetime.strptime(iso_date, '%Y-%m-%d').strftime('%d.%m.%Y')
        except (TypeError, ValueError):
            pass
    return (raw_text or '').strip() or '—'


def make_table(headers: list) -> QTableWidget:
    """Создаёт таблицу только для чтения с типовыми настройками."""
    table = QTableWidget()
    table.setColumnCount(len(headers))
    table.setHorizontalHeaderLabels(headers)
    header = table.horizontalHeader()
    header.setSectionResizeMode(QHeaderView.ResizeToContents)
    header.setStretchLastSection(True)
    table.verticalHeader().setVisible(False)
    table.setEditTriggers(QAbstractItemView.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectRows)
    table.setSelectionMode(QAbstractItemView.SingleSelection)
    table.setAlternatingRowColors(True)
    table.setWordWrap(False)
    return table


def muted_label(text: str = '') -> QLabel:
    label = QLabel(text)
    label.setObjectName('Muted')
    label.setWordWrap(True)
    return label
