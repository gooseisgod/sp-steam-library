"""Форма добавления и редактирования игры (панель администратора)."""
import sqlite3

from PyQt5.QtCore import QDate, Qt, QTimer
from PyQt5.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateEdit,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

import db
from gui.steam_mark import app_icon, make_mark_label


def parse_price(text: str, field_name: str):
    """Проверяет, что цена — неотрицательное число. Возвращает float."""
    value = (text or '').strip().replace(',', '.').replace(' ', '')
    if not value:
        raise ValueError(f'Поле «{field_name}» обязательно для заполнения.')
    try:
        number = float(value)
    except ValueError:
        raise ValueError(
            f'Поле «{field_name}» должно быть числом.\n'
            'Буквы и другие символы недопустимы. Пример: 1499.00'
        )
    if number < 0:
        raise ValueError(f'Поле «{field_name}» не может быть отрицательным.')
    return round(number, 2)


class GameFormDialog(QDialog):
    """Диалог создания/редактирования игры."""

    def __init__(self, game_id=None, parent=None):
        super().__init__(parent)
        self.game_id = game_id
        self.is_edit = game_id is not None
        self._updating_genres = False

        self.setWindowTitle(
            'Редактирование игры' if self.is_edit else 'Новая игра'
        )
        self.setWindowIcon(app_icon())
        self.setMinimumSize(620, 680)
        self.resize(640, 700)

        outer = QVBoxLayout()
        outer.setContentsMargins(26, 12, 26, 12)
        outer.setSpacing(6)

        brand_row = QHBoxLayout()
        brand_row.setSpacing(8)
        brand_row.addWidget(make_mark_label(22, '#C6D4DF', '#66C0F4'))
        kicker = QLabel('ПАНЕЛЬ АДМИНИСТРАТОРА')
        kicker.setObjectName('Kicker')
        brand_row.addWidget(kicker)
        brand_row.addStretch()
        outer.addLayout(brand_row)

        title = QLabel(
            'Редактирование игры' if self.is_edit else 'Добавление игры'
        )
        title.setAlignment(Qt.AlignCenter)
        title.setObjectName('DialogTitle')
        outer.addWidget(title)

        form = QFormLayout()
        form.setSpacing(6)
        form.setLabelAlignment(Qt.AlignRight)

        self.title_input = QLineEdit()
        self.title_input.setMinimumHeight(34)
        self.title_input.setPlaceholderText('Название игры')

        self.developer_combo = QComboBox()
        self.developer_combo.setEditable(True)
        self.developer_combo.setInsertPolicy(QComboBox.NoInsert)
        self.developer_combo.setMinimumHeight(34)
        self.developer_combo.setToolTip('Можно выбрать существующего или ввести нового')
        self._load_combo(self.developer_combo, db.get_developers())

        self.publisher_combo = QComboBox()
        self.publisher_combo.setEditable(True)
        self.publisher_combo.setInsertPolicy(QComboBox.NoInsert)
        self.publisher_combo.setMinimumHeight(34)
        self.publisher_combo.setToolTip('Можно выбрать существующего или ввести нового')
        self._load_combo(self.publisher_combo, db.get_publishers())

        self.release_edit = QDateEdit()
        self.release_edit.setCalendarPopup(True)
        self.release_edit.setDisplayFormat('dd.MM.yyyy')
        self.release_edit.setDate(QDate.currentDate())
        self.release_edit.setMinimumHeight(34)

        self.no_date_check = QCheckBox('Дата не указана')
        self.no_date_check.toggled.connect(
            lambda checked: self.release_edit.setEnabled(not checked)
        )

        date_row = QHBoxLayout()
        date_row.setSpacing(10)
        date_row.addWidget(self.release_edit, stretch=1)
        date_row.addWidget(self.no_date_check)

        self.price_input = QLineEdit()
        self.price_input.setMinimumHeight(34)
        self.price_input.setPlaceholderText('Например: 1499.00 (буквы недопустимы)')

        self.low_input = QLineEdit()
        self.low_input.setMinimumHeight(34)
        self.low_input.setPlaceholderText('Например: 499.00 (буквы недопустимы)')

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText('Краткое описание (необязательно)')
        self.description_input.setMinimumHeight(52)

        form.addRow('Название:', self.title_input)
        form.addRow('Разработчик:', self.developer_combo)
        form.addRow('Издатель:', self.publisher_combo)
        form.addRow('Дата выхода:', date_row)
        form.addRow('Текущая цена, ₽:', self.price_input)
        form.addRow('Истор. минимум, ₽:', self.low_input)
        form.addRow('Описание:', self.description_input)
        outer.addLayout(form)

        genres_header = QHBoxLayout()
        genres_header.addWidget(QLabel('Жанры (от 1 до 3):'))
        genres_header.addStretch()
        add_genre_btn = QPushButton('+ Добавить жанр')
        add_genre_btn.setProperty('secondary', True)
        add_genre_btn.setMinimumHeight(30)
        add_genre_btn.clicked.connect(self._add_genre)
        genres_header.addWidget(add_genre_btn)
        outer.addLayout(genres_header)

        self.genres_list = QListWidget()
        self.genres_list.setMinimumHeight(100)
        self.genres_list.itemChanged.connect(self._on_genre_changed)
        outer.addWidget(self.genres_list, stretch=1)

        hint = QLabel('Отметьте от одного до трёх жанров.')
        hint.setObjectName('Muted')
        outer.addWidget(hint)

        buttons = QHBoxLayout()
        buttons.setSpacing(10)
        buttons.addStretch()

        cancel_btn = QPushButton('Отмена')
        cancel_btn.setProperty('secondary', True)
        cancel_btn.setMinimumHeight(42)
        cancel_btn.setMinimumWidth(130)
        cancel_btn.clicked.connect(self.reject)
        buttons.addWidget(cancel_btn)

        save_btn = QPushButton('Сохранить')
        save_btn.setMinimumHeight(42)
        save_btn.setMinimumWidth(150)
        save_btn.clicked.connect(self._save)
        buttons.addWidget(save_btn)
        outer.addLayout(buttons)

        self.setLayout(outer)
        self._load_genres()
        if self.is_edit:
            self._load_game()

    # ==================================================
    # ЗАГРУЗКА ДАННЫХ
    # ==================================================

    @staticmethod
    def _load_combo(combo: QComboBox, rows):
        combo.clear()
        for row in rows:
            combo.addItem(row['name'])
        combo.setEditText('')

    def _load_genres(self, selected=None):
        selected = {name.casefold() for name in (selected or [])}
        self._updating_genres = True
        self.genres_list.clear()
        for genre in db.get_genres():
            item = QListWidgetItem(genre['name'])
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            item.setCheckState(
                Qt.Checked if genre['name'].casefold() in selected else Qt.Unchecked
            )
            item.setData(Qt.UserRole, genre['id'])
            self.genres_list.addItem(item)
        self._updating_genres = False

    def _load_game(self):
        game = db.get_game(self.game_id)
        if game is None:
            QMessageBox.warning(self, 'Ошибка', 'Игра не найдена.')
            return

        self.title_input.setText(game.get('title') or '')
        self.developer_combo.setEditText(game.get('developer') or '')
        self.publisher_combo.setEditText(game.get('publisher') or '')
        self.price_input.setText(
            '' if game.get('current_price') is None
            else f"{game['current_price']:.2f}"
        )
        self.low_input.setText(
            '' if game.get('historical_low') is None
            else f"{game['historical_low']:.2f}"
        )
        self.description_input.setPlainText(game.get('short_description') or '')

        if game.get('release_date'):
            date = QDate.fromString(game['release_date'], 'yyyy-MM-dd')
            if date.isValid():
                self.release_edit.setDate(date)
                self.no_date_check.setChecked(False)
            else:
                self.no_date_check.setChecked(True)
        else:
            self.no_date_check.setChecked(True)

        self._load_genres(game.get('genres') or [])
        QTimer.singleShot(0, self._scroll_to_checked_genre)

    def _scroll_to_checked_genre(self):
        """Прокручивает список жанров к первому отмеченному."""
        for index in range(self.genres_list.count()):
            item = self.genres_list.item(index)
            if item.checkState() == Qt.Checked:
                self.genres_list.scrollToItem(item)
                break

    # ==================================================
    # ЖАНРЫ
    # ==================================================

    def _on_genre_changed(self, item: QListWidgetItem):
        if self._updating_genres:
            return
        checked = [
            self.genres_list.item(i)
            for i in range(self.genres_list.count())
            if self.genres_list.item(i).checkState() == Qt.Checked
        ]
        if len(checked) > 3:
            self._updating_genres = True
            item.setCheckState(Qt.Unchecked)
            self._updating_genres = False
            QMessageBox.warning(
                self, 'Жанры',
                'Можно выбрать не более трёх жанров.'
            )

    def _add_genre(self):
        name, ok = QInputDialog.getText(
            self, 'Новый жанр', 'Введите название жанра:'
        )
        if not ok:
            return
        new_id = None
        try:
            new_id = db.add_reference('genres', name)
        except ValueError as exc:
            QMessageBox.warning(self, 'Жанр', str(exc))
            return
        except sqlite3.Error as exc:
            QMessageBox.critical(self, 'Ошибка базы данных', str(exc))
            return

        self._updating_genres = True
        self._load_genres(self.selected_genres())
        self._updating_genres = False

        for i in range(self.genres_list.count()):
            item = self.genres_list.item(i)
            if item.data(Qt.UserRole) == new_id:
                item.setCheckState(Qt.Checked)
                break

    def selected_genres(self) -> list:
        result = []
        for i in range(self.genres_list.count()):
            item = self.genres_list.item(i)
            if item.checkState() == Qt.Checked:
                result.append(item.text())
        return result

    # ==================================================
    # СОХРАНЕНИЕ
    # ==================================================

    def _save(self):
        title = self.title_input.text().strip()
        if not title:
            QMessageBox.warning(self, 'Ошибка', 'Введите название игры.')
            self.title_input.setFocus()
            return

        developer = self.developer_combo.currentText().strip()
        publisher = self.publisher_combo.currentText().strip()
        if not developer:
            QMessageBox.warning(self, 'Ошибка', 'Укажите разработчика.')
            self.developer_combo.setFocus()
            return
        if not publisher:
            QMessageBox.warning(self, 'Ошибка', 'Укажите издателя.')
            self.publisher_combo.setFocus()
            return

        try:
            current_price = parse_price(self.price_input.text(), 'Текущая цена')
            historical_low = parse_price(
                self.low_input.text(), 'Исторический минимум'
            )
        except ValueError as exc:
            QMessageBox.warning(self, 'Ошибка ввода', str(exc))
            return

        if self.no_date_check.isChecked():
            release_date = None
        else:
            release_date = self.release_edit.date().toString('yyyy-MM-dd')

        genres = self.selected_genres()
        if not genres:
            QMessageBox.warning(
                self, 'Ошибка', 'Выберите хотя бы один жанр.'
            )
            return
        if len(genres) > 3:
            QMessageBox.warning(
                self, 'Ошибка', 'Можно выбрать не более трёх жанров.'
            )
            return

        description = self.description_input.toPlainText().strip()

        try:
            if self.is_edit:
                ok = db.update_game(
                    self.game_id, title, developer, publisher,
                    release_date, current_price, historical_low,
                    genres, description,
                )
                if not ok:
                    QMessageBox.warning(
                        self, 'Ошибка', 'Запись не найдена в базе данных.'
                    )
                    return
            else:
                db.add_manual_game(
                    title, developer, publisher, release_date,
                    current_price, historical_low, genres, description,
                )
        except ValueError as exc:
            QMessageBox.warning(self, 'Ошибка', str(exc))
            return
        except sqlite3.Error as exc:
            QMessageBox.critical(
                self, 'Ошибка базы данных',
                f'Не удалось сохранить игру:\n{exc}'
            )
            return

        self.accept()
