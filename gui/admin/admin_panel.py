"""Главная панель администратора с под-вкладками."""
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QTabWidget, QVBoxLayout, QWidget

from gui.admin.games_admin import GamesAdmin
from gui.admin.references_admin import ReferencesAdmin
from gui.admin.users_admin import UsersAdmin


class AdminPanel(QWidget):
    """CRUD игр, справочники и пользователи."""

    data_changed = pyqtSignal()
    references_changed = pyqtSignal()

    def __init__(self, user_id=None, parent=None):
        super().__init__(parent)

        outer = QVBoxLayout()
        outer.setContentsMargins(8, 8, 8, 8)
        outer.setSpacing(8)

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        # Чуть больше отступа, чтобы длинные подписи вкладок не обрезались.
        self.tabs.setStyleSheet(
            'QTabBar::tab { min-width: 104px; padding-left: 16px; '
            'padding-right: 16px; }'
        )

        self.games_admin = GamesAdmin()
        self.references_admin = ReferencesAdmin()
        self.users_admin = UsersAdmin(current_user_id=user_id)

        self.games_admin.data_changed.connect(self.data_changed.emit)
        self.references_admin.references_changed.connect(
            self._on_references_changed
        )

        self.tabs.addTab(self.games_admin, 'Игры')
        self.tabs.addTab(self.references_admin, 'Справочники')
        self.tabs.addTab(self.users_admin, 'Пользователи')

        outer.addWidget(self.tabs)
        self.setLayout(outer)

    def _on_references_changed(self):
        # После переименования справочника обновляем таблицу игр.
        self.games_admin._load()
        self.references_changed.emit()
