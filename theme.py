"""Управление темой оформления: Steam (по умолчанию) и Steam Dark.

Палитра и стили — по скриншотам настольного Steam. Выбор сохраняется
в настройках пользователя Qt ('light' — основная тема Steam, 'dark' —
её более тёмный вариант Steam Dark) и применяется при следующем запуске.
"""
import logging

from PyQt5.QtCore import QEvent, QObject, QSettings
from PyQt5.QtGui import QColor, QPalette
from PyQt5.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QStyledItemDelegate,
)

import styles

logger = logging.getLogger(__name__)

ORGANIZATION = 'SP Steam Library'
APPLICATION = 'SP Steam Library'
THEME_KEY = 'ui/theme'
VALID_THEMES = ('light', 'dark')

_popup_filter = None


class _CompactItemDelegate(QStyledItemDelegate):
    """Чуть более компактные строки, чтобы список не обрезался."""

    def sizeHint(self, option, index):
        size = super().sizeHint(option, index)
        size.setHeight(option.fontMetrics.height() + 8)
        return size


class _PopupFrameFilter(QObject):
    """Убирает светлую системную рамку у выпадающих списков."""

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Show:
            try:
                if obj.metaObject().className() == 'QComboBoxPrivateContainer':
                    self._style_popup(obj)
            except RuntimeError:
                pass
        return False

    @staticmethod
    def _style_popup(popup):
        app = QApplication.instance()
        name = app.property('sp_theme') if app is not None else 'light'
        colors = styles.get_palette(name)
        popup.setStyleSheet(
            'QComboBoxPrivateContainer {'
            f" background-color: {colors['COLOR_PANEL']};"
            f" border: 1px solid {colors['COLOR_BORDER_STRONG']};"
            '}'
        )

        view = popup.findChild(QAbstractItemView)
        if view is not None and not isinstance(
            view.itemDelegate(), _CompactItemDelegate
        ):
            view.setItemDelegate(_CompactItemDelegate(view))


def _install_popup_filter(app):
    global _popup_filter
    if _popup_filter is None:
        _popup_filter = _PopupFrameFilter()
        app.installEventFilter(_popup_filter)


def _settings() -> QSettings:
    return QSettings(ORGANIZATION, APPLICATION)


def _build_palette(theme: str) -> QPalette:
    """Палитра Qt для темы: помогает виджетам, не покрытым QSS."""
    colors = styles.get_palette(theme)
    pal = QPalette()
    pal.setColor(QPalette.Window, QColor(colors['COLOR_BG']))
    pal.setColor(QPalette.WindowText, QColor(colors['COLOR_TEXT']))
    pal.setColor(QPalette.Base, QColor(colors['COLOR_INPUT_BG']))
    pal.setColor(QPalette.AlternateBase, QColor(colors['COLOR_ROW_ALT']))
    pal.setColor(QPalette.ToolTipBase, QColor(colors['COLOR_TOOLTIP_BG']))
    pal.setColor(QPalette.ToolTipText, QColor(colors['COLOR_TOOLTIP_TEXT']))
    pal.setColor(QPalette.Text, QColor(colors['COLOR_TEXT']))
    pal.setColor(QPalette.Button, QColor(colors['COLOR_PANEL_ALT']))
    pal.setColor(QPalette.ButtonText, QColor(colors['COLOR_TEXT']))
    pal.setColor(QPalette.BrightText, QColor('#ffffff'))
    pal.setColor(QPalette.Link, QColor(colors['COLOR_ACCENT_INK']))
    pal.setColor(QPalette.LinkVisited, QColor(colors['COLOR_ACCENT_INK']))
    pal.setColor(QPalette.Highlight, QColor(colors['COLOR_ACCENT']))
    pal.setColor(QPalette.HighlightedText, QColor('#ffffff'))
    pal.setColor(QPalette.Light, QColor(colors['COLOR_BORDER_STRONG']))
    pal.setColor(QPalette.Midlight, QColor(colors['COLOR_BORDER']))
    pal.setColor(QPalette.Mid, QColor(colors['COLOR_BORDER']))
    pal.setColor(QPalette.Dark, QColor(colors['COLOR_HEADER']))
    pal.setColor(QPalette.Shadow, QColor('#000000'))
    for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText):
        pal.setColor(QPalette.Disabled, role, QColor(colors['COLOR_TEXT_DIM']))
    if hasattr(QPalette, 'PlaceholderText'):
        pal.setColor(QPalette.PlaceholderText, QColor(colors['COLOR_TEXT_DIM']))
    return pal


def _apply(app, theme: str):
    app.setPalette(_build_palette(theme))
    app.setStyleSheet(styles.get_style(theme))
    app.setProperty('sp_theme', theme)
    _install_popup_filter(app)


def current_theme() -> str:
    """Возвращает сохранённую тему; по умолчанию — основная тема Steam."""
    value = _settings().value(THEME_KEY, 'light')
    return value if value in VALID_THEMES else 'light'


def apply_theme(app, theme: str = None) -> str:
    """Применяет тему к приложению, не меняя сохранённую настройку."""
    theme = theme if theme in VALID_THEMES else current_theme()
    _apply(app, theme)
    return theme


def set_theme(app, theme: str, save: bool = True) -> str:
    """Применяет и (по умолчанию) сохраняет выбранную тему."""
    if theme not in VALID_THEMES:
        theme = 'light'
    _apply(app, theme)
    if save:
        settings = _settings()
        settings.setValue(THEME_KEY, theme)
        settings.sync()
        logger.info('Тема оформления сохранена: %s', theme)
    return theme


def toggle_theme(app) -> str:
    """Переключает основную тему Steam и Steam Dark, возвращает новую."""
    theme = 'dark' if current_theme() == 'light' else 'light'
    return set_theme(app, theme)
