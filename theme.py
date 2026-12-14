"""Управление темой оформления: светлая (по умолчанию) и тёмная.

Выбор сохраняется в настройках пользователя Qt и применяется при
следующем запуске приложения.
"""
import logging

from PyQt5.QtCore import QEvent, QObject, QSettings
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
        size.setHeight(option.fontMetrics.height() + 6)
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
        colors = styles.DARK if name == 'dark' else styles.LIGHT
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


def current_theme() -> str:
    """Возвращает сохранённую тему; по умолчанию — светлая."""
    value = _settings().value(THEME_KEY, 'light')
    return value if value in VALID_THEMES else 'light'


def apply_theme(app, theme: str = None) -> str:
    """Применяет тему к приложению, не меняя сохранённую настройку."""
    theme = theme if theme in VALID_THEMES else current_theme()
    app.setStyleSheet(styles.get_style(theme))
    app.setProperty('sp_theme', theme)
    _install_popup_filter(app)
    return theme


def set_theme(app, theme: str, save: bool = True) -> str:
    """Применяет и (по умолчанию) сохраняет выбранную тему."""
    if theme not in VALID_THEMES:
        theme = 'light'
    app.setStyleSheet(styles.get_style(theme))
    app.setProperty('sp_theme', theme)
    _install_popup_filter(app)
    if save:
        settings = _settings()
        settings.setValue(THEME_KEY, theme)
        settings.sync()
        logger.info('Тема оформления сохранена: %s', theme)
    return theme


def toggle_theme(app) -> str:
    """Переключает светлую и тёмную темы, возвращает новую."""
    theme = 'dark' if current_theme() == 'light' else 'light'
    return set_theme(app, theme)
