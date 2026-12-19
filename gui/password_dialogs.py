"""Диалоги восстановления и смены пароля."""
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

import db
from gui.steam_mark import app_icon


class ForgotPasswordDialog(QDialog):
    """Восстановление: логин + кодовое слово → новый пароль."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Восстановление пароля')
        self.setWindowIcon(app_icon())
        self.setMinimumSize(500, 440)
        self._username = None

        layout = QVBoxLayout()
        layout.setContentsMargins(40, 28, 40, 28)
        layout.setSpacing(14)

        title = QLabel('Восстановление пароля')
        title.setAlignment(Qt.AlignCenter)
        title.setObjectName('DialogTitle')
        layout.addWidget(title)

        self.stack = QStackedWidget()
        self.stack.addWidget(self._build_step1())
        self.stack.addWidget(self._build_step2())
        layout.addWidget(self.stack, stretch=1)

        self.setLayout(layout)

    def _build_step1(self):
        page = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(12)

        info = QLabel(
            'Введите логин и кодовое слово,\n'
            'указанное при регистрации.'
        )
        info.setAlignment(Qt.AlignCenter)
        info.setObjectName('Muted')
        layout.addWidget(info)

        self.fp_username = QLineEdit()
        self.fp_username.setPlaceholderText('Логин')
        self.fp_username.setMinimumHeight(44)

        self.fp_codeword = QLineEdit()
        self.fp_codeword.setPlaceholderText('Кодовое слово')
        self.fp_codeword.setMinimumHeight(44)
        self.fp_codeword.returnPressed.connect(self._check_codeword)

        check_btn = QPushButton('Проверить')
        check_btn.setMinimumHeight(46)
        check_btn.clicked.connect(self._check_codeword)

        layout.addWidget(self.fp_username)
        layout.addWidget(self.fp_codeword)
        layout.addSpacing(8)
        layout.addWidget(check_btn)
        page.setLayout(layout)
        return page

    def _build_step2(self):
        page = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(12)

        info = QLabel('Кодовое слово верно!\nВведите новый пароль.')
        info.setAlignment(Qt.AlignCenter)
        info.setObjectName('SuccessText')
        layout.addWidget(info)

        self.fp_new_pass = QLineEdit()
        self.fp_new_pass.setPlaceholderText('Новый пароль')
        self.fp_new_pass.setEchoMode(QLineEdit.Password)
        self.fp_new_pass.setMinimumHeight(44)

        self.fp_confirm = QLineEdit()
        self.fp_confirm.setPlaceholderText('Повторите новый пароль')
        self.fp_confirm.setEchoMode(QLineEdit.Password)
        self.fp_confirm.setMinimumHeight(44)
        self.fp_confirm.returnPressed.connect(self._save_new_password)

        save_btn = QPushButton('Сохранить пароль')
        save_btn.setMinimumHeight(46)
        save_btn.clicked.connect(self._save_new_password)

        layout.addWidget(self.fp_new_pass)
        layout.addWidget(self.fp_confirm)
        layout.addSpacing(8)
        layout.addWidget(save_btn)
        page.setLayout(layout)
        return page

    def _check_codeword(self):
        username = self.fp_username.text().strip()
        codeword = self.fp_codeword.text().strip()
        if not username or not codeword:
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля.')
            return
        if not db.verify_codeword(username, codeword):
            QMessageBox.warning(self, 'Ошибка', 'Неверный логин или кодовое слово.')
            return
        self._username = username
        self.stack.setCurrentIndex(1)

    def _save_new_password(self):
        new_pass = self.fp_new_pass.text()
        confirm = self.fp_confirm.text()
        if not new_pass or not confirm:
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля.')
            return
        if new_pass != confirm:
            QMessageBox.warning(self, 'Ошибка', 'Пароли не совпадают.')
            return
        if len(new_pass) < 4:
            QMessageBox.warning(self, 'Ошибка', 'Пароль слишком короткий (мин. 4 символа).')
            return
        if db.set_new_password(self._username, new_pass):
            QMessageBox.information(
                self, 'Готово',
                'Пароль изменён. Войдите с новым паролем.'
            )
            self.accept()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Не удалось изменить пароль.')


class ChangePasswordDialog(QDialog):
    """Смена пароля для залогиненного пользователя."""

    def __init__(self, user_id, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.setWindowTitle('Смена пароля')
        self.setWindowIcon(app_icon())
        self.setMinimumSize(500, 420)

        layout = QVBoxLayout()
        layout.setContentsMargins(40, 28, 40, 28)
        layout.setSpacing(14)

        title = QLabel('Смена пароля')
        title.setAlignment(Qt.AlignCenter)
        title.setObjectName('DialogTitle')
        layout.addWidget(title)

        self.old_pass = QLineEdit()
        self.old_pass.setPlaceholderText('Текущий пароль')
        self.old_pass.setEchoMode(QLineEdit.Password)
        self.old_pass.setMinimumHeight(44)

        self.new_pass = QLineEdit()
        self.new_pass.setPlaceholderText('Новый пароль')
        self.new_pass.setEchoMode(QLineEdit.Password)
        self.new_pass.setMinimumHeight(44)

        self.confirm = QLineEdit()
        self.confirm.setPlaceholderText('Повторите новый пароль')
        self.confirm.setEchoMode(QLineEdit.Password)
        self.confirm.setMinimumHeight(44)
        self.confirm.returnPressed.connect(self._save)

        save_btn = QPushButton('Сохранить')
        save_btn.setMinimumHeight(46)
        save_btn.clicked.connect(self._save)

        layout.addWidget(self.old_pass)
        layout.addWidget(self.new_pass)
        layout.addWidget(self.confirm)
        layout.addSpacing(8)
        layout.addWidget(save_btn)
        layout.addStretch()

        self.setLayout(layout)

    def _save(self):
        old = self.old_pass.text()
        new = self.new_pass.text()
        confirm = self.confirm.text()

        if not old or not new or not confirm:
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля.')
            return
        if new != confirm:
            QMessageBox.warning(self, 'Ошибка', 'Новые пароли не совпадают.')
            return
        if len(new) < 4:
            QMessageBox.warning(self, 'Ошибка', 'Пароль слишком короткий (мин. 4 символа).')
            return
        if not db.change_password(self.user_id, old, new):
            QMessageBox.warning(self, 'Ошибка', 'Неверный текущий пароль.')
            return
        QMessageBox.information(self, 'Готово', 'Пароль изменён.')
        self.accept()
