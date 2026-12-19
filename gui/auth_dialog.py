"""
Экран авторизации при запуске приложения.

Роли:
* Пользователь — поиск игр и личное избранное;
* Администратор — дополнительно CRUD-панель и статистика по всей базе.

Без входа в систему работа невозможна: ТЗ требует разграничение ролей.
"""
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (
    QApplication,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

import config
import db
import theme
from gui.steam_mark import app_icon, make_mark_label


class AuthDialog(QDialog):
    """Диалог входа и регистрации. После успеха self.user — dict."""

    def __init__(self, parent=None, start_page: int = 0):
        super().__init__(parent)
        self.setObjectName('AuthDialog')
        self.setWindowTitle('Вход в SP Steam Library')
        self.setWindowIcon(app_icon())
        self.setMinimumSize(720, 620)
        self.resize(720, 620)
        self.user = None

        layout = QVBoxLayout()
        layout.setContentsMargins(26, 16, 26, 18)
        layout.setSpacing(5)

        top = QHBoxLayout()
        top.setSpacing(8)
        about_btn = QPushButton('О программе')
        about_btn.setProperty('secondary', True)
        about_btn.setMinimumHeight(34)
        about_btn.setMinimumWidth(140)
        about_btn.clicked.connect(self._show_about)
        top.addWidget(about_btn)
        top.addStretch()

        theme_btn = QPushButton('Тёмная тема')
        theme_btn.setProperty('secondary', True)
        theme_btn.setCheckable(True)
        theme_btn.setChecked(theme.current_theme() == 'dark')
        theme_btn.setMinimumHeight(34)
        theme_btn.setMinimumWidth(140)
        theme_btn.setToolTip('Более тёмный вариант оформления Steam')
        theme_btn.toggled.connect(self._toggle_theme)
        top.addWidget(theme_btn)
        layout.addLayout(top)

        mark = make_mark_label(54, '#C6D4DF', '#66C0F4')
        layout.addWidget(mark, 0, Qt.AlignHCenter)

        title = QLabel('<span style="color:#66C0F4;">SP</span> Steam Library')
        title.setAlignment(Qt.AlignCenter)
        title.setTextFormat(Qt.RichText)
        title.setObjectName('BrandTitle')
        layout.addWidget(title)

        subtitle = QLabel(config.APP_SUBTITLE.upper())
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setObjectName('AuthSubtitle')
        layout.addWidget(subtitle)

        # ---------- Карточка входа ----------
        card_row = QHBoxLayout()
        card_row.setContentsMargins(0, 6, 0, 0)
        card = QFrame()
        card.setObjectName('AuthCard')
        card.setFixedWidth(530)
        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(26, 18, 26, 20)
        card_layout.setSpacing(0)

        self.stack = QStackedWidget()
        self.stack.setObjectName('AuthStack')
        self.stack.addWidget(self._build_start_page())
        self.stack.addWidget(self._build_login_page())
        self.stack.addWidget(self._build_register_page())
        self.stack.setCurrentIndex(start_page if 0 <= start_page <= 2 else 0)
        card_layout.addWidget(self.stack)
        card.setLayout(card_layout)

        card_row.addStretch(1)
        card_row.addWidget(card)
        card_row.addStretch(1)
        layout.addLayout(card_row, stretch=1)

        self.setLayout(layout)

    # =========================================================
    # СТРАНИЦЫ
    # =========================================================

    def _build_start_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(12)
        layout.setContentsMargins(10, 4, 10, 4)

        hint = QLabel('Войдите, чтобы получить доступ к личной библиотеке.')
        hint.setAlignment(Qt.AlignCenter)
        hint.setObjectName('Muted')
        layout.addWidget(hint)
        layout.addSpacing(4)

        login_btn = QPushButton('Вход')
        login_btn.setMinimumHeight(48)
        login_btn.setFont(QFont('Segoe UI', 13, QFont.DemiBold))
        login_btn.setCursor(Qt.PointingHandCursor)
        login_btn.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        layout.addWidget(login_btn)

        register_btn = QPushButton('Регистрация')
        register_btn.setProperty('secondary', True)
        register_btn.setMinimumHeight(48)
        register_btn.setFont(QFont('Segoe UI', 13, QFont.DemiBold))
        register_btn.setCursor(Qt.PointingHandCursor)
        register_btn.clicked.connect(lambda: self.stack.setCurrentIndex(2))
        layout.addWidget(register_btn)

        note = QLabel(
            'Новые пользователи получают роль «Пользователь».\n'
            'Учётная запись администратора создаётся при первом запуске.'
        )
        note.setAlignment(Qt.AlignCenter)
        note.setObjectName('Dim')
        note.setWordWrap(True)
        layout.addSpacing(6)
        layout.addWidget(note)

        page.setLayout(layout)
        return page

    def _build_login_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(10)
        layout.setContentsMargins(4, 2, 4, 2)

        header = QLabel('Вход в аккаунт')
        header.setAlignment(Qt.AlignCenter)
        header.setObjectName('DialogTitle')
        layout.addWidget(header)
        layout.addSpacing(2)

        self.login_username = QLineEdit()
        self.login_username.setPlaceholderText('Логин')
        self.login_username.setMinimumHeight(42)

        self.login_password = QLineEdit()
        self.login_password.setPlaceholderText('Пароль')
        self.login_password.setEchoMode(QLineEdit.Password)
        self.login_password.setMinimumHeight(42)
        self.login_password.returnPressed.connect(self._do_login)

        login_btn = QPushButton('Войти')
        login_btn.setMinimumHeight(44)
        login_btn.setCursor(Qt.PointingHandCursor)
        login_btn.clicked.connect(self._do_login)

        forgot_btn = QPushButton('Забыли пароль?')
        forgot_btn.setProperty('secondary', True)
        forgot_btn.setMinimumHeight(36)
        forgot_btn.setCursor(Qt.PointingHandCursor)
        forgot_btn.clicked.connect(self._open_forgot_password)

        back_btn = QPushButton('← Назад')
        back_btn.setProperty('secondary', True)
        back_btn.setMinimumHeight(36)
        back_btn.setCursor(Qt.PointingHandCursor)
        back_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))

        layout.addWidget(self.login_username)
        layout.addWidget(self.login_password)
        layout.addSpacing(2)
        layout.addWidget(login_btn)
        layout.addWidget(forgot_btn)
        layout.addWidget(back_btn)

        page.setLayout(layout)
        return page

    def _build_register_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(8)
        layout.setContentsMargins(4, 0, 4, 0)

        header = QLabel('Регистрация')
        header.setAlignment(Qt.AlignCenter)
        header.setObjectName('DialogTitle')
        layout.addWidget(header)
        layout.addSpacing(2)

        self.reg_username = QLineEdit()
        self.reg_username.setPlaceholderText('Логин')
        self.reg_username.setMinimumHeight(40)

        self.reg_password = QLineEdit()
        self.reg_password.setPlaceholderText('Пароль (минимум 4 символа)')
        self.reg_password.setEchoMode(QLineEdit.Password)
        self.reg_password.setMinimumHeight(40)

        self.reg_confirm = QLineEdit()
        self.reg_confirm.setPlaceholderText('Повторите пароль')
        self.reg_confirm.setEchoMode(QLineEdit.Password)
        self.reg_confirm.setMinimumHeight(40)

        self.reg_codeword = QLineEdit()
        self.reg_codeword.setPlaceholderText('Кодовое слово (для восстановления пароля)')
        self.reg_codeword.setMinimumHeight(40)

        reg_btn = QPushButton('Зарегистрироваться')
        reg_btn.setMinimumHeight(44)
        reg_btn.setCursor(Qt.PointingHandCursor)
        reg_btn.clicked.connect(self._do_register)

        back_btn = QPushButton('← Назад')
        back_btn.setProperty('secondary', True)
        back_btn.setMinimumHeight(36)
        back_btn.setCursor(Qt.PointingHandCursor)
        back_btn.clicked.connect(lambda: self.stack.setCurrentIndex(0))

        layout.addWidget(self.reg_username)
        layout.addWidget(self.reg_password)
        layout.addWidget(self.reg_confirm)
        layout.addWidget(self.reg_codeword)
        layout.addSpacing(2)
        layout.addWidget(reg_btn)
        layout.addWidget(back_btn)

        page.setLayout(layout)
        return page

    # =========================================================
    # ДЕЙСТВИЯ
    # =========================================================

    def _do_login(self):
        username = self.login_username.text().strip()
        password = self.login_password.text()
        if not username or not password:
            QMessageBox.warning(self, 'Ошибка', 'Заполните логин и пароль.')
            return

        user = db.verify_user(username, password)
        if not user:
            QMessageBox.warning(
                self, 'Ошибка',
                'Неверный логин или пароль.\n'
                'Проверьте раскладку клавиатуры и Caps Lock.'
            )
            return

        self.user = user
        self.accept()

    def _do_register(self):
        username = self.reg_username.text().strip()
        password = self.reg_password.text()
        confirm = self.reg_confirm.text()
        codeword = self.reg_codeword.text().strip()

        if not username or not password:
            QMessageBox.warning(self, 'Ошибка', 'Заполните логин и пароль.')
            return
        if len(username) < 3:
            QMessageBox.warning(self, 'Ошибка', 'Логин слишком короткий (минимум 3 символа).')
            return
        if len(password) < 4:
            QMessageBox.warning(self, 'Ошибка', 'Пароль слишком короткий (минимум 4 символа).')
            return
        if password != confirm:
            QMessageBox.warning(self, 'Ошибка', 'Пароли не совпадают.')
            return

        ok = db.create_user(username, password, codeword or None, role_id=1)
        if not ok:
            QMessageBox.warning(self, 'Ошибка', 'Такой логин уже занят.')
            return

        QMessageBox.information(self, 'Готово', f'Пользователь «{username}» создан.')
        self.user = db.verify_user(username, password)
        self.accept()

    def _open_forgot_password(self):
        from gui.password_dialogs import ForgotPasswordDialog
        ForgotPasswordDialog(self).exec_()

    def _toggle_theme(self, dark: bool):
        theme.set_theme(
            QApplication.instance(), 'dark' if dark else 'light'
        )

    def _show_about(self):
        QMessageBox.information(
            self,
            'О программе',
            f'<h3>{config.APP_TITLE}</h3>'
            '<p>Учебная практика: поиск игр через Steam Store API, '
            'личная библиотека «Избранное», статистика и CRUD-панель '
            'администратора.</p>'
            '<p><b>Технологии:</b> Python 3, PyQt5, SQLite, requests.</p>'
            '<p><b>Источники данных:</b> Steam Store API, CheapShark API, '
            'ЦБ РФ (курс USD/RUB).</p>',
        )
