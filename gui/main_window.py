"""Главное окно приложения SP Steam Library."""
from PyQt5.QtCore import QSize, Qt
from PyQt5.QtWidgets import (
    QAction,
    QApplication,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

import config
import currency
import theme
from gui.admin.admin_panel import AdminPanel
from gui.library_tab import LibraryTab
from gui.password_dialogs import ChangePasswordDialog
from gui.search_tab import SearchTab
from gui.steam_mark import app_icon, avatar_icon, make_mark_label
from gui.stats_tab import StatsTab


class MainWindow(QMainWindow):
    """Главное окно с вкладками Поиск / Библиотека / Статистика / Админ."""

    def __init__(self, user: dict):
        super().__init__()
        self.user = user
        self._new_window = None

        self.setWindowTitle(f'{config.APP_TITLE} — {user["username"]}')
        self.setWindowIcon(app_icon())
        self.resize(config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        self.setMinimumSize(config.MIN_WINDOW_WIDTH, config.MIN_WINDOW_HEIGHT)

        central = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ---------- Шапка в стиле клиента Steam ----------
        header = QFrame()
        header.setObjectName('HeaderBar')
        top = QHBoxLayout(header)
        top.setContentsMargins(20, 11, 20, 11)
        top.setSpacing(12)

        brand_mark = make_mark_label(40, '#C6D4DF', '#66C0F4')
        brand_mark.setToolTip('SP Steam Library — собственный знак')
        top.addWidget(brand_mark, 0, Qt.AlignVCenter)

        title_box = QVBoxLayout()
        title_box.setSpacing(0)
        app_title = QLabel(
            '<span style="color:#66C0F4;">SP</span> STEAM LIBRARY'
        )
        app_title.setObjectName('AppTitle')
        app_title.setTextFormat(Qt.RichText)
        subtitle = QLabel(config.APP_SUBTITLE.upper())
        subtitle.setObjectName('AppSubtitle')
        title_box.addWidget(app_title)
        title_box.addWidget(subtitle)
        top.addLayout(title_box)
        top.addStretch(1)

        currency_label = QLabel('ВАЛЮТА')
        currency_label.setObjectName('HeaderLabel')
        top.addWidget(currency_label)

        self.currency_combo = QComboBox()
        self.currency_combo.setObjectName('HeaderCombo')
        self.currency_combo.setFixedHeight(34)
        self.currency_combo.setMinimumWidth(138)
        self.currency_combo.setCursor(Qt.PointingHandCursor)
        self.currency_combo.setToolTip(
            'Валюта отображения цен. Курсы доллара и гривны — по данным ЦБ РФ.'
        )
        for code, _symbol, _name in currency.CURRENCIES:
            self.currency_combo.addItem(currency.currency_label(code), code)
        saved_index = self.currency_combo.findData(currency.current_currency())
        self.currency_combo.setCurrentIndex(max(saved_index, 0))
        self.currency_combo.currentIndexChanged.connect(
            self._on_currency_changed
        )
        top.addWidget(self.currency_combo)

        divider = QFrame()
        divider.setObjectName('HeaderDivider')
        divider.setFixedSize(1, 26)
        top.addWidget(divider)

        self.user_btn = QPushButton(
            f"{user['username']}  ·  {user['role']}  ▾"
        )
        self.user_btn.setObjectName('UserChip')
        self.user_btn.setIcon(avatar_icon(user['username'], 26))
        self.user_btn.setIconSize(QSize(26, 26))
        self.user_btn.setFixedHeight(38)
        self.user_btn.setCursor(Qt.PointingHandCursor)
        self.user_btn.setToolTip(
            'Меню пользователя: смена пароля, тема, смена учётной записи'
        )
        self.user_btn.clicked.connect(self._show_user_menu)
        top.addWidget(self.user_btn)

        layout.addWidget(header)

        # ---------- Вкладки ----------
        self.tabs = QTabWidget()
        self.tabs.setObjectName('MainTabs')
        self.tabs.setDocumentMode(True)
        self.tabs.currentChanged.connect(self._on_tab_changed)

        self.search_tab = SearchTab(user)
        self.library_tab = LibraryTab(user)
        self.stats_tab = StatsTab(user)
        self.admin_panel = None

        self.tabs.addTab(self.search_tab, 'Поиск')
        self.tabs.addTab(self.library_tab, 'Моя библиотека')
        self.tabs.addTab(self.stats_tab, 'Статистика')

        if user.get('role') == 'Администратор':
            self.admin_panel = AdminPanel(user_id=user['id'])
            self.admin_panel.data_changed.connect(self._on_data_changed)
            self.admin_panel.references_changed.connect(self._on_data_changed)
            self.tabs.addTab(self.admin_panel, 'Администрирование')

        self.search_tab.library_changed.connect(self._on_data_changed)
        self.library_tab.library_changed.connect(self._on_data_changed)

        layout.addWidget(self.tabs, stretch=1)
        central.setLayout(layout)
        self.setCentralWidget(central)

        self.statusBar().setSizeGripEnabled(False)
        self.statusBar().showMessage(self._status_text())

    # ==================================================
    # ОБНОВЛЕНИЕ ДАННЫХ
    # ==================================================

    def _status_text(self) -> str:
        return (
            f"Вы вошли как {self.user['username']} ({self.user['role']})  •  "
            f'Валюта: {currency.currency_name()}  •  '
            'Поиск: Steam Store API, исторический минимум: CheapShark'
        )

    def _on_data_changed(self):
        """Обновляет зависимые вкладки после изменения данных."""
        try:
            self.library_tab.refresh()
            self.stats_tab.refresh()
            self.search_tab.refresh_favorite_state()
        except Exception:
            # Обновление не должно ронять приложение; ошибки уже
            # показываются в конкретных вкладках.
            pass
        self.statusBar().showMessage(self._status_text())

    # ==================================================
    # ВАЛЮТА
    # ==================================================

    def _select_currency(self, code: str):
        index = self.currency_combo.findData(code)
        if index < 0:
            return
        self.currency_combo.blockSignals(True)
        self.currency_combo.setCurrentIndex(index)
        self.currency_combo.blockSignals(False)

    def _on_currency_changed(self, _index=None):
        code = self.currency_combo.currentData()
        if not code or code == currency.current_currency():
            return

        refreshed = False
        if code != currency.BASE_CURRENCY:
            QApplication.setOverrideCursor(Qt.WaitCursor)
            try:
                refreshed = currency.refresh_rates()
            except Exception:
                refreshed = False
            finally:
                QApplication.restoreOverrideCursor()

            if not currency.rates_available(code):
                QMessageBox.warning(
                    self, 'Валюта',
                    'Не удалось получить курсы ЦБ РФ.\n\n'
                    'Проверьте подключение к интернету. Для отображения '
                    'цен остаётся российский рубль.',
                )
                self._select_currency(currency.current_currency())
                return

        if not currency.set_current(code):
            self._select_currency(currency.current_currency())
            return

        self._refresh_prices()
        if code != currency.BASE_CURRENCY and not refreshed:
            self.statusBar().showMessage(
                'Используется сохранённый курс ЦБ. ' + self._status_text()
            )
        else:
            self.statusBar().showMessage(self._status_text())

    def _refresh_prices(self):
        """Перерисовывает цены на всех вкладках после смены валюты."""
        try:
            self.search_tab.refresh_currency()
            self.library_tab.refresh()
            self.stats_tab.refresh()
            if self.admin_panel is not None:
                self.admin_panel.games_admin._load()
        except Exception:
            pass

    def _on_tab_changed(self, index: int):
        widget = self.tabs.widget(index)
        if widget is self.library_tab:
            self.library_tab.refresh()
        elif widget is self.stats_tab:
            self.stats_tab.refresh()
        elif self.admin_panel is not None and widget is self.admin_panel:
            self.admin_panel.games_admin._load()

    # ==================================================
    # МЕНЮ ПОЛЬЗОВАТЕЛЯ
    # ==================================================

    def _show_user_menu(self):
        menu = QMenu(self)

        info = QAction(
            f"{self.user['username']} — {self.user['role']}", self
        )
        info.setEnabled(False)
        menu.addAction(info)
        menu.addSeparator()

        change_pw = QAction('Сменить пароль', self)
        change_pw.triggered.connect(self._change_password)
        menu.addAction(change_pw)

        theme_action = QAction('Тёмная тема', self)
        theme_action.setCheckable(True)
        theme_action.setChecked(theme.current_theme() == 'dark')
        theme_action.toggled.connect(self._toggle_theme)
        menu.addAction(theme_action)

        switch = QAction('Сменить пользователя', self)
        switch.triggered.connect(self._switch_user)
        menu.addAction(switch)

        menu.addSeparator()
        about = QAction('О программе', self)
        about.triggered.connect(self._show_about)
        menu.addAction(about)

        menu.exec_(self.user_btn.mapToGlobal(
            self.user_btn.rect().bottomLeft()
        ))

    def _change_password(self):
        ChangePasswordDialog(self.user['id'], self).exec_()

    def _toggle_theme(self, dark: bool):
        theme_name = theme.set_theme(
            QApplication.instance(), 'dark' if dark else 'light'
        )
        label = 'Steam Dark' if theme_name == 'dark' else 'Steam'
        self.statusBar().showMessage(
            f'Включена тема {label}. {self._status_text()}'
        )

    def _switch_user(self):
        from gui.auth_dialog import AuthDialog

        auth = AuthDialog(self, start_page=1)
        if auth.exec_() != AuthDialog.Accepted or not auth.user:
            return
        if auth.user['id'] == self.user['id']:
            QMessageBox.information(
                self, 'Вход', 'Вы уже вошли под этой учётной записью.'
            )
            return

        self._new_window = MainWindow(auth.user)
        self._new_window.show()
        self.close()

    def _show_about(self):
        QMessageBox.information(
            self,
            'О программе',
            f'<h3>{config.APP_TITLE}</h3>'
            '<p>Учебная практика. Поиск игр Steam, личная библиотека, '
            'сортировка, статистика и CRUD-панель администратора.</p>'
            '<p><b>Технологии:</b> Python 3, PyQt5, SQLite, requests.</p>'
            '<p><b>Источники:</b> Steam Store API, CheapShark API, '
            'ЦБ РФ (курс USD/RUB).</p>',
        )
