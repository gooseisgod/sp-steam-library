"""Диалог подробной информации об игре из локальной библиотеки."""
from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtGui import QDesktopServices
from PyQt5.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from gui.steam_mark import app_icon, make_mark_label
from gui.utils import format_date, format_price


class GameDetailsDialog(QDialog):
    """Показывает сохранённую в БД игру."""

    def __init__(self, game: dict, parent=None):
        super().__init__(parent)
        self.game = game
        self.setWindowTitle(game.get('title') or 'Игра')
        self.setWindowIcon(app_icon())
        self.setMinimumSize(680, 560)
        self.resize(720, 600)

        outer = QVBoxLayout()
        outer.setContentsMargins(24, 20, 24, 20)
        outer.setSpacing(14)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        content = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(12)

        brand_row = QHBoxLayout()
        brand_row.setSpacing(8)
        brand_row.addWidget(make_mark_label(26, '#C6D4DF', '#66C0F4'))
        kicker = QLabel('ИГРА ИЗ ЛИЧНОЙ БИБЛИОТЕКИ')
        kicker.setObjectName('Kicker')
        brand_row.addWidget(kicker)
        brand_row.addStretch()
        layout.addLayout(brand_row)

        title = QLabel(game.get('title') or 'Без названия')
        title.setObjectName('EntityTitle')
        title.setWordWrap(True)
        layout.addWidget(title)

        genres = game.get('genres') or []
        if genres:
            genre_row = QHBoxLayout()
            genre_row.setSpacing(6)
            for genre in genres:
                badge = QLabel(genre)
                badge.setObjectName('Badge')
                genre_row.addWidget(badge)
            genre_row.addStretch()
            layout.addLayout(genre_row)

        price = QLabel(format_price(game.get('current_price')))
        price.setObjectName('PriceValue')
        layout.addWidget(price)

        low_text = format_price(game.get('historical_low'))
        info_text = (
            f"<p><b>Разработчик:</b> {game.get('developer') or '—'}</p>"
            f"<p><b>Издатель:</b> {game.get('publisher') or '—'}</p>"
            f"<p><b>Дата выхода:</b> "
            f"{format_date(game.get('release_date'), game.get('release_date_raw'))}</p>"
            f"<p><b>Исторический минимум:</b> {low_text}</p>"
        )
        info = QLabel(info_text)
        info.setTextFormat(Qt.RichText)
        info.setWordWrap(True)
        layout.addWidget(info)

        description = (game.get('short_description') or '').strip()
        if description:
            desc_title = QLabel('Описание')
            desc_title.setObjectName('SectionTitle')
            layout.addWidget(desc_title)
            desc = QLabel(description)
            desc.setWordWrap(True)
            desc.setObjectName('Muted')
            layout.addWidget(desc)

        layout.addStretch()
        content.setLayout(layout)
        scroll.setWidget(content)
        outer.addWidget(scroll, stretch=1)

        buttons = QHBoxLayout()
        if game.get('steam_appid'):
            steam_btn = QPushButton('Открыть в Steam')
            steam_btn.setProperty('secondary', True)
            steam_btn.setMinimumHeight(40)
            steam_btn.clicked.connect(self._open_steam)
            buttons.addWidget(steam_btn)
        buttons.addStretch()

        close_btn = QPushButton('Закрыть')
        close_btn.setMinimumHeight(40)
        close_btn.setMinimumWidth(130)
        close_btn.clicked.connect(self.accept)
        buttons.addWidget(close_btn)
        outer.addLayout(buttons)

        self.setLayout(outer)

    def _open_steam(self):
        QDesktopServices.openUrl(
            QUrl(f"https://store.steampowered.com/app/{self.game['steam_appid']}/")
        )
