"""
Вкладка «Поиск»: запрос к Steam Store API, таблица результатов,
панель подробной карточки и добавление игры в личное избранное.
"""
import sqlite3

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSplitter,
    QStackedWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import db
import currency
import steam_api
from gui.steam_mark import make_mark_label
from gui.utils import format_date, format_price, format_usd, make_table, muted_label

DISCOUNT_COLOR = QColor('#a4d007')
PRICE_COLOR = QColor('#beee11')


class SearchTab(QWidget):
    """Поиск игр через Steam Store API."""

    library_changed = pyqtSignal()

    def __init__(self, user: dict, parent=None):
        super().__init__(parent)
        self.user = user
        self._details_cache = {}
        self._regional_prices = {}
        self._current_appid = None
        self._details = None
        self._results = []
        self._query = ''

        outer = QVBoxLayout()
        outer.setContentsMargins(16, 16, 16, 16)
        outer.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel('Поиск игр в Steam')
        title.setObjectName('SectionTitle')
        header.addWidget(title)
        header.addStretch()
        source = QLabel('Источник: Steam Store API + CheapShark')
        source.setObjectName('SourceBadge')
        header.addWidget(source, 0, Qt.AlignVCenter)
        outer.addLayout(header)

        search_row = QHBoxLayout()
        search_row.setSpacing(10)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            'Введите название игры, например: Portal, The Witcher 3...'
        )
        self.search_input.setMinimumHeight(42)
        self.search_input.returnPressed.connect(self._on_search)

        self.search_btn = QPushButton('Найти')
        self.search_btn.setMinimumHeight(42)
        self.search_btn.setMinimumWidth(120)
        self.search_btn.setCursor(Qt.PointingHandCursor)
        self.search_btn.clicked.connect(self._on_search)

        search_row.addWidget(self.search_input, stretch=1)
        search_row.addWidget(self.search_btn)
        outer.addLayout(search_row)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)

        # ---------- Левая часть: результаты ----------
        left = QFrame()
        left.setObjectName('Panel')
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(12, 12, 12, 12)
        left_layout.setSpacing(8)

        self.results_table = make_table(['Название', 'Цена', 'Скидка'])
        header_view = self.results_table.horizontalHeader()
        header_view.setStretchLastSection(False)
        header_view.setSectionResizeMode(0, QHeaderView.Stretch)
        header_view.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header_view.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.results_table.currentCellChanged.connect(self._on_current_changed)
        left_layout.addWidget(self.results_table, stretch=1)

        self.results_label = QLabel(
            'Введите запрос и нажмите «Найти». '
            'Данные загружаются из Steam Store API.'
        )
        self.results_label.setObjectName('Muted')
        self.results_label.setWordWrap(True)
        left_layout.addWidget(self.results_label)
        left.setLayout(left_layout)

        # ---------- Правая часть: карточка ----------
        right = QFrame()
        right.setObjectName('Panel')
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(0, 0, 0, 0)

        self.right_stack = QStackedWidget()

        placeholder = QWidget()
        placeholder_layout = QVBoxLayout()
        placeholder_layout.setAlignment(Qt.AlignCenter)
        placeholder_layout.setSpacing(12)
        placeholder_layout.setContentsMargins(24, 24, 24, 24)

        placeholder_mark = make_mark_label(72, '#C6D4DF', '#66C0F4')
        placeholder_layout.addWidget(placeholder_mark, 0, Qt.AlignHCenter)

        placeholder_title = QLabel('Карточка игры')
        placeholder_title.setObjectName('EmptyTitle')
        placeholder_title.setAlignment(Qt.AlignCenter)
        placeholder_layout.addWidget(placeholder_title)

        placeholder_label = QLabel(
            'Выберите игру в результатах поиска,\n'
            'чтобы посмотреть подробную карточку.'
        )
        placeholder_label.setObjectName('PlaceholderText')
        placeholder_label.setAlignment(Qt.AlignCenter)
        placeholder_label.setWordWrap(True)
        placeholder_layout.addWidget(placeholder_label)
        placeholder.setLayout(placeholder_layout)
        self.right_stack.addWidget(placeholder)

        details_page = QWidget()
        details_layout = QVBoxLayout()
        details_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        content = QWidget()
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(18, 18, 18, 18)
        content_layout.setSpacing(10)

        self.details_title = QLabel()
        self.details_title.setObjectName('EntityTitle')
        self.details_title.setWordWrap(True)
        content_layout.addWidget(self.details_title)

        self.details_meta = QLabel()
        self.details_meta.setObjectName('Muted')
        self.details_meta.setWordWrap(True)
        content_layout.addWidget(self.details_meta)

        price_row = QHBoxLayout()
        price_row.setSpacing(10)
        self.details_price = QLabel()
        self.details_price.setObjectName('PriceValue')
        price_row.addWidget(self.details_price)
        self.discount_label = QLabel()
        self.discount_label.setObjectName('DiscountBadge')
        self.discount_label.hide()
        price_row.addWidget(self.discount_label, 0, Qt.AlignVCenter)
        price_row.addStretch()
        content_layout.addLayout(price_row)

        self.region_notice = QLabel()
        self.region_notice.setObjectName('ErrorText')
        self.region_notice.setWordWrap(True)
        self.region_notice.hide()
        content_layout.addWidget(self.region_notice)

        self.details_low = QLabel()
        self.details_low.setObjectName('Muted')
        self.details_low.setWordWrap(True)
        content_layout.addWidget(self.details_low)

        self.details_release = QLabel()
        self.details_release.setObjectName('Muted')
        content_layout.addWidget(self.details_release)

        self.details_genres = QLabel()
        self.details_genres.setObjectName('Muted')
        self.details_genres.setWordWrap(True)
        content_layout.addWidget(self.details_genres)

        divider = QFrame()
        divider.setObjectName('Divider')
        divider.setFrameShape(QFrame.HLine)
        content_layout.addWidget(divider)

        self.details_desc = QLabel()
        self.details_desc.setWordWrap(True)
        self.details_desc.setObjectName('Muted')
        content_layout.addWidget(self.details_desc)

        content_layout.addStretch()
        content.setLayout(content_layout)
        scroll.setWidget(content)
        details_layout.addWidget(scroll, stretch=1)

        buttons = QHBoxLayout()
        buttons.setContentsMargins(18, 0, 18, 18)
        buttons.setSpacing(10)

        self.refresh_btn = QPushButton('Обновить карточку')
        self.refresh_btn.setProperty('secondary', True)
        self.refresh_btn.setMinimumHeight(42)
        self.refresh_btn.setMinimumWidth(170)
        self.refresh_btn.clicked.connect(self._reload_current_details)
        buttons.addWidget(self.refresh_btn)

        buttons.addStretch()
        self.add_btn = QPushButton('Добавить в избранное')
        self.add_btn.setMinimumHeight(42)
        self.add_btn.setMinimumWidth(230)
        self.add_btn.clicked.connect(self._add_to_library)
        buttons.addWidget(self.add_btn)
        details_layout.addLayout(buttons)

        details_page.setLayout(details_layout)
        self.right_stack.addWidget(details_page)

        right_layout.addWidget(self.right_stack)
        right.setLayout(right_layout)
        right.setMinimumWidth(460)

        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setSizes([690, 480])
        outer.addWidget(splitter, stretch=1)

        self.setLayout(outer)

    # ==================================================
    # ОФОРМЛЕНИЕ ЯЧЕЕК ТАБЛИЦЫ
    # ==================================================

    @staticmethod
    def _style_price_item(item: QTableWidgetItem, text: str):
        """Цена в списке результатов — зелёная, как в каталоге Steam."""
        item.setText(text)
        has_price = bool(text and text != '—')
        font = item.font()
        font.setBold(has_price)
        item.setFont(font)
        if has_price:
            item.setForeground(PRICE_COLOR)
        else:
            item.setData(Qt.ForegroundRole, None)

    @staticmethod
    def _style_discount_item(item: QTableWidgetItem, discount: int):
        """Скидка в списке результатов — зелёная и жирная."""
        has_discount = bool(discount)
        item.setText(f'-{discount}%' if has_discount else '')
        font = item.font()
        font.setBold(has_discount)
        item.setFont(font)
        if has_discount:
            item.setForeground(DISCOUNT_COLOR)
        else:
            item.setData(Qt.ForegroundRole, None)

    # ==================================================
    # ПОИСК
    # ==================================================

    def _on_search(self):
        query = self.search_input.text().strip()
        if not query:
            QMessageBox.warning(self, 'Поиск', 'Введите название игры.')
            return

        self.results_table.setRowCount(0)
        self.right_stack.setCurrentIndex(0)
        self.results_label.setText('Поиск...')
        self._current_appid = None
        self._details = None
        self._results = []
        self._query = query
        self.region_notice.hide()

        QApplication.setOverrideCursor(Qt.WaitCursor)
        self.search_btn.setEnabled(False)
        QApplication.processEvents()
        try:
            results = steam_api.search_games(query)
        except steam_api.ApiError as exc:
            QMessageBox.warning(self, 'Ошибка поиска', str(exc))
            self.results_label.setText('Не удалось выполнить поиск. Проверьте подключение к интернету.')
            return
        except Exception as exc:  # неожиданная ошибка — не роняем приложение
            QMessageBox.critical(self, 'Ошибка поиска', f'Неожиданная ошибка:\n{exc}')
            return
        finally:
            QApplication.restoreOverrideCursor()
            self.search_btn.setEnabled(True)

        self._populate_results(results, query)

    def _populate_results(self, results: list, query: str):
        self._results = list(results)
        self._query = query
        self.results_table.setRowCount(len(results))
        for row, item in enumerate(results):
            title_item = QTableWidgetItem(item['title'])
            title_item.setData(Qt.UserRole, item['appid'])
            price_item = QTableWidgetItem()
            self._style_price_item(
                price_item, format_price(item['price_final'])
            )
            item['ru_discount_percent'] = item.get('discount_percent') or 0
            discount = item.get('discount_percent') or 0
            discount_item = QTableWidgetItem()
            self._style_discount_item(discount_item, discount)
            self.results_table.setItem(row, 0, title_item)
            self.results_table.setItem(row, 1, price_item)
            self.results_table.setItem(row, 2, discount_item)

        # В долларах и гривнах сразу подгружаем цены игр, недоступных
        # в ru, чтобы они появились в списке, а не только после клика.
        self._refresh_result_prices()

        if results:
            self.results_label.setText(
                f'Найдено игр: {len(results)} по запросу «{query}». '
                'Выберите игру для просмотра карточки.'
            )
            self.results_table.setCurrentCell(0, 0)
        else:
            self.results_label.setText(
                f'По запросу «{query}» ничего не найдено. '
                'Попробуйте изменить формулировку.'
            )

    # ==================================================
    # КАРТОЧКА
    # ==================================================

    def _on_current_changed(self, current_row, _current_col,
                            _previous_row, _previous_col):
        if current_row < 0:
            return
        item = self.results_table.item(current_row, 0)
        if item is None:
            return
        appid = item.data(Qt.UserRole)
        if appid is None or appid == self._current_appid:
            return
        self._current_appid = appid
        self._load_details(appid)

    def _load_details(self, appid: int):
        display_currency = currency.current_currency()
        cache_key = (appid, display_currency)
        if cache_key in self._details_cache:
            details = self._details_cache[cache_key]
        else:
            QApplication.setOverrideCursor(Qt.WaitCursor)
            self.results_label.setText('Загрузка карточки игры...')
            QApplication.processEvents()
            try:
                try:
                    details = steam_api.get_game_details(appid)
                except steam_api.RegionBlockedError:
                    details = None
                    if display_currency != currency.BASE_CURRENCY:
                        details = self._load_regional_details(
                            appid, display_currency
                        )
                    if details is None:
                        details = self._blocked_details(appid)
                        self.results_label.setText(
                            'Игра заблокирована или недоступна в вашем регионе.'
                        )
                    else:
                        self.results_label.setText(
                            'Игра недоступна в регионе ru — показана цена '
                            f'региона {currency.country_name(details["price_region"])}.'
                        )
            except steam_api.ApiError as exc:
                QMessageBox.warning(self, 'Ошибка загрузки', str(exc))
                self.right_stack.setCurrentIndex(0)
                self.results_label.setText('Не удалось загрузить карточку игры.')
                return
            except Exception as exc:
                QMessageBox.critical(
                    self, 'Ошибка загрузки', f'Неожиданная ошибка:\n{exc}'
                )
                return
            finally:
                QApplication.restoreOverrideCursor()

            # Заглушку для заблокированной игры кэшируем только в рублях:
            # неудачный запрос цены в USD/UAH должен повторяться, иначе
            # «нет цены» залипнет до ручного обновления карточки.
            if details.get('blocked_in_ru') or display_currency == currency.BASE_CURRENCY:
                self._details_cache[cache_key] = details

        # Строку результатов обновляем и при попадании в кэш: иначе после
        # повторного поиска в таблице остаётся «—», хотя карточка уже
        # показывает цену региона.
        if details.get('blocked_in_ru'):
            self._remember_result_price(details)
            country = details.get('price_region') or currency.region(
                details.get('native_currency')
            )
            self.results_label.setText(
                'Игра недоступна в регионе ru — показана цена '
                f'региона {currency.country_name(country)}.'
            )
        elif details.get('region_blocked'):
            self.results_label.setText(
                'Игра заблокирована или недоступна в вашем регионе.'
            )
        else:
            self.results_label.setText('Карточка загружена.')

        self._details = details
        in_library = False
        local_game = db.get_game_by_appid(appid)
        if local_game:
            in_library = db.is_in_library(self.user['id'], local_game['id'])
        self._render_details(details, in_library)

    def _load_regional_details(self, appid: int, display_currency: str):
        """
        Запрашивает карточку в регионе выбранной валюты (US/UA), если
        игра заблокирована в России. Цена Steam остаётся в родной валюте,
        а current_price переводится в рубли для хранения в базе.
        """
        country = currency.region(display_currency)
        try:
            details = steam_api.get_game_details(appid, country=country)
        except steam_api.ApiError:
            return None

        native = details.get('price_native')
        if native is None:
            native = details.get('current_price')
        native_currency = details.get('currency') or display_currency

        details['native_price'] = native
        details['native_currency'] = native_currency
        details['price_region'] = country
        details['blocked_in_ru'] = True
        details['current_price'] = currency.convert_to_rub(
            native, native_currency
        )
        return details

    def _native_price_text(self, details: dict) -> str:
        formatted = details.get('price_formatted') or ''
        if formatted:
            return formatted
        return currency.format_native(
            details.get('native_price'),
            details.get('native_currency') or currency.BASE_CURRENCY,
        )

    def _result_price_text(self, item: dict) -> str:
        code = currency.current_currency()
        entry = self._regional_prices.get((item.get('appid'), code))
        if entry:
            formatted = entry.get('formatted') or ''
            if formatted:
                return formatted
            return currency.format_native(
                entry.get('amount'), entry.get('currency') or code
            )
        return format_price(item.get('price_final'))

    def _refresh_result_prices(self):
        """
        Обновляет колонку цен во всех строках результатов.

        Обычные игры пересчитываются из рублей. Для игр без цены в ru
        (заблокированных) в USD/UAH выполняется один дополнительный
        запрос поиска в регионе валюты — так цены появляются у всех
        строк сразу, без необходимости открывать каждую карточку.
        """
        code = currency.current_currency()

        if code != currency.BASE_CURRENCY and self._results and self._query:
            missing = [
                item['appid'] for item in self._results
                if item.get('appid') is not None
                and item.get('price_final') is None
                and (item['appid'], code) not in self._regional_prices
            ]
            if missing:
                QApplication.setOverrideCursor(Qt.WaitCursor)
                try:
                    self.results_label.setText(
                        'Загрузка цен в выбранной валюте...'
                    )
                    QApplication.processEvents()
                    regional = steam_api.search_games(
                        self._query, country=currency.region(code)
                    )
                except steam_api.ApiError:
                    regional = []
                except Exception:
                    regional = []
                finally:
                    QApplication.restoreOverrideCursor()

                for item in regional:
                    appid = item.get('appid')
                    amount = item.get('price_final')
                    if appid is None or amount is None:
                        continue
                    native_currency = item.get('currency') or code
                    self._regional_prices[(appid, code)] = {
                        'amount': amount,
                        'currency': native_currency,
                        'formatted': currency.format_native(
                            amount, native_currency
                        ),
                        'discount': item.get('discount_percent') or 0,
                    }

        for row, item in enumerate(self._results):
            entry = self._regional_prices.get((item.get('appid'), code))
            price_item = self.results_table.item(row, 1)
            if price_item is not None:
                self._style_price_item(
                    price_item, self._result_price_text(item)
                )

            if entry is not None:
                discount = entry.get('discount') or 0
            else:
                discount = item.get('ru_discount_percent') or 0
            item['discount_percent'] = discount

            discount_item = self.results_table.item(row, 2)
            if discount_item is not None:
                self._style_discount_item(discount_item, discount)

    def _remember_result_price(self, details: dict):
        """Показывает цену региона в строке результатов поиска."""
        appid = details.get('appid')
        native_currency = details.get('native_currency')
        if appid is None or not native_currency:
            return
        self._regional_prices[(appid, native_currency)] = {
            'amount': details.get('native_price'),
            'currency': native_currency,
            'formatted': details.get('price_formatted') or '',
            'discount': details.get('discount_percent') or 0,
        }
        for row, item in enumerate(self._results):
            if item.get('appid') != appid:
                continue
            item['discount_percent'] = details.get('discount_percent') or 0

            price_item = self.results_table.item(row, 1)
            if price_item is not None:
                self._style_price_item(
                    price_item, self._result_price_text(item)
                )

            discount = item['discount_percent']
            discount_item = self.results_table.item(row, 2)
            if discount_item is not None:
                self._style_discount_item(discount_item, discount)
            break

    def _blocked_details(self, appid: int) -> dict:
        """Карточка-заглушка для игры, недоступной в регионе ru."""
        title = f'App {appid}'
        for item in self._results:
            if item.get('appid') == appid:
                title = item.get('title') or title
                break
        return {
            'appid': int(appid),
            'title': title,
            'developers': [],
            'publishers': [],
            'release_date': None,
            'release_date_raw': '',
            'current_price': None,
            'currency': 'RUB',
            'discount_percent': 0,
            'genres': [],
            'header_image': '',
            'short_description': '',
            'historical_low': None,
            'historical_low_usd': None,
            'historical_low_date': None,
            'historical_low_note': '',
            'is_free': False,
            'region_blocked': True,
        }

    def _render_details(self, details: dict, in_library: bool):
        self.details_title.setText(details.get('title') or 'Без названия')
        is_native = bool(details.get('blocked_in_ru'))

        if details.get('region_blocked'):
            self.details_meta.setText(
                'Steam Store API • данные ограничены для региона ru'
            )
            self.details_price.hide()
            self.discount_label.hide()
            self.region_notice.setText(
                'Игра заблокирована или недоступна в вашем регионе (ru). '
                'Steam не предоставляет для неё цену, жанры и описание.'
            )
            self.region_notice.show()
            self.details_low.setText(
                'Исторический минимум: н/д — игра недоступна в регионе.'
            )
            self.details_release.setText('Дата выхода: —')
            self.details_genres.setText('Жанры: —')
            self.details_desc.setText(
                'Описание отсутствует: игра заблокирована в вашем регионе. '
                'Попробуйте найти другую игру или воспользуйтесь поиском '
                'на сайте Steam.'
            )
            self.add_btn.setText('Недоступно в регионе')
            self.add_btn.setEnabled(False)
            self.right_stack.setCurrentIndex(1)
            return

        self.details_price.show()
        if is_native:
            country = details.get('price_region') or currency.region(
                details.get('native_currency')
            )
            native_currency = details.get('native_currency') or 'USD'
            symbol = currency.CURRENCY_SYMBOLS.get(native_currency, native_currency)
            self.region_notice.setText(
                'Игра недоступна в регионе ru. Показана цена для региона '
                f'{currency.country_name(country)} ({symbol}).'
            )
            self.region_notice.show()
        else:
            self.region_notice.hide()

        developers = ', '.join(details.get('developers') or []) or '—'
        publishers = ', '.join(details.get('publishers') or []) or '—'
        meta = f'{developers} • {publishers}'
        if is_native:
            country = details.get('price_region') or ''
            meta += f' • регион {country.upper()}'
        self.details_meta.setText(meta)

        price = details.get('current_price')
        if is_native:
            self.details_price.setText(self._native_price_text(details))
        else:
            self.details_price.setText(format_price(price))
        discount = details.get('discount_percent') or 0
        if discount:
            self.discount_label.setText(f'-{discount}%')
            self.discount_label.show()
        else:
            self.discount_label.hide()

        low = details.get('historical_low')
        low_usd = details.get('historical_low_usd')
        low_date = details.get('historical_low_date')
        if low is not None:
            low_text = format_price(low)
            if low_date:
                low_text += f' (на {low_date})'
            self.details_low.setText(
                f'Исторический минимум: {low_text}  •  {details.get("historical_low_note", "")}'
            )
        elif low_usd is not None:
            self.details_low.setText(
                f'Исторический минимум: {format_usd(low_usd)}. '
                f'{details.get("historical_low_note", "")}'
            )
        else:
            self.details_low.setText(
                'Исторический минимум: н/д '
                '(нет данных CheapShark или курса ЦБ)'
            )

        self.details_release.setText(
            'Дата выхода: '
            + format_date(details.get('release_date'), details.get('release_date_raw'))
        )
        genres = ', '.join(details.get('genres') or []) or '—'
        self.details_genres.setText(f'Жанры: {genres}')
        self.details_desc.setText(
            details.get('short_description') or 'Описание отсутствует.'
        )

        if is_native:
            self.add_btn.setText('Недоступно в регионе')
            self.add_btn.setEnabled(False)
        elif in_library:
            self.add_btn.setText('✓ Уже в избранном')
            self.add_btn.setEnabled(False)
        else:
            self.add_btn.setText('Добавить в избранное')
            self.add_btn.setEnabled(True)

        self.right_stack.setCurrentIndex(1)

    def refresh_currency(self):
        """Перерисовывает цены после смены валюты отображения."""
        self._refresh_result_prices()
        if self._details is not None:
            code = currency.current_currency()
            needs_reload = False
            if self._details.get('region_blocked') and code != currency.BASE_CURRENCY:
                needs_reload = True
            elif self._details.get('blocked_in_ru') and (
                code == currency.BASE_CURRENCY
                or code != self._details.get('native_currency')
            ):
                needs_reload = True

            if needs_reload:
                self._reload_current_details()
                return

            appid = self._details.get('appid')
            local_game = db.get_game_by_appid(appid) if appid else None
            in_library = bool(
                local_game
                and db.is_in_library(self.user['id'], local_game['id'])
            )
            self._render_details(self._details, in_library)

    def _reload_current_details(self):
        if self._current_appid is None:
            return
        self._details_cache.pop(
            (self._current_appid, currency.current_currency()), None
        )
        self._load_details(self._current_appid)

    # ==================================================
    # ИЗБРАННОЕ
    # ==================================================

    def _add_to_library(self):
        if (
            not self._details
            or self._details.get('region_blocked')
            or self._details.get('blocked_in_ru')
        ):
            return
        try:
            _game_id, added = db.add_game_to_library(
                self.user['id'], self._details
            )
        except sqlite3.Error as exc:
            QMessageBox.critical(
                self, 'Ошибка базы данных',
                f'Не удалось сохранить игру:\n{exc}'
            )
            return

        if added:
            QMessageBox.information(
                self, 'Готово',
                f'Игра «{self._details["title"]}» добавлена в избранное.'
            )
            self.library_changed.emit()
        else:
            QMessageBox.information(
                self, 'Избранное',
                'Эта игра уже есть в вашем избранном.'
            )
        self._render_details(self._details, True)

    def refresh_favorite_state(self):
        """Обновляет кнопку, если игру добавили/удалили в другой вкладке."""
        if self._current_appid is None or self._details is None:
            return
        local_game = db.get_game_by_appid(self._current_appid)
        in_library = bool(
            local_game and db.is_in_library(self.user['id'], local_game['id'])
        )
        self._render_details(self._details, in_library)
