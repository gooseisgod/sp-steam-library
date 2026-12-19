"""
Темы оформления приложения: Steam (по умолчанию) и Steam Dark.

Единая палитра по скриншотам настольного Steam: тёмно-синий фон #1B2838,
шапка #171A21, панели #16202D, стальные полосы #2A475E, синие ссылки
#66C0F4, акцент #1A9FFF, зелёные цена #BEEE11 и скидка #4C6B22.
Тема переключается в меню пользователя и на экране входа, выбор
сохраняется в настройках Qt.
"""
import os

from config import APP_DIR

# =========================================================
# ПАЛИТРЫ
# =========================================================
# Основная тема Steam (хранится в настройках как 'light').
STEAM = {
    'COLOR_BG': '#1b2838',
    'COLOR_PANEL': '#16202d',
    'COLOR_PANEL_ALT': '#1e2f42',
    'COLOR_PANEL_HOVER': '#2a475e',
    'COLOR_BORDER': '#2a3f55',
    'COLOR_BORDER_STRONG': '#3d5a73',
    'COLOR_TEXT': '#c6d4df',
    'COLOR_TEXT_MUTED': '#8f98a0',
    'COLOR_TEXT_DIM': '#6b7a88',
    'COLOR_ACCENT': '#1a9fff',
    'COLOR_ACCENT_HOVER': '#33a8ff',
    'COLOR_ACCENT_DARK': '#1173c4',
    'COLOR_ACCENT_INK': '#66c0f4',
    'COLOR_ACCENT_SOFT': '#2a475e',
    'COLOR_SUCCESS': '#beee11',
    'COLOR_SUCCESS_SOFT': '#4c6b22',
    'COLOR_DISCOUNT_TEXT': '#a4d007',
    'COLOR_DANGER': '#ff7a7a',
    'COLOR_DANGER_SOFT': '#4a1f24',
    'COLOR_WARNING': '#f5c451',
    'COLOR_WARNING_SOFT': '#4a3b14',
    'COLOR_GOLD': '#f5c451',
    'COLOR_ON_ACCENT': '#ffffff',
    'COLOR_ROW_ALT': '#141e2a',
    'COLOR_TOOLTIP_BG': '#2a475e',
    'COLOR_TOOLTIP_TEXT': '#ffffff',
    'COLOR_HEADER': '#171a21',
    'COLOR_HEADER_LINE': '#0e141b',
    'COLOR_HEADER_ITEM_BG': '#223247',
    'COLOR_HEADER_MUTED': '#8f98a0',
    'COLOR_BAND': '#2a475e',
    'COLOR_BAND_MUTED': '#c6d4df',
    'COLOR_INPUT_BG': '#10202e',
    'COLOR_TABLE_HEADER': '#2a475e',
    'COLOR_TABLE_HEADER_TEXT': '#c6d4df',
    'COLOR_SELECTION_BG': '#2f5a7a',
    'COLOR_SELECTION_TEXT': '#ffffff',
    'COLOR_SCROLL_HANDLE': '#3d5a73',
    'COLOR_SCROLL_HANDLE_HOVER': '#66c0f4',
}

# Более тёмный вариант Steam (хранится как 'dark').
STEAM_DARK = {
    'COLOR_BG': '#0e141b',
    'COLOR_PANEL': '#121a24',
    'COLOR_PANEL_ALT': '#17222e',
    'COLOR_PANEL_HOVER': '#1f3347',
    'COLOR_BORDER': '#1f3347',
    'COLOR_BORDER_STRONG': '#2a475e',
    'COLOR_TEXT': '#c6d4df',
    'COLOR_TEXT_MUTED': '#8f98a0',
    'COLOR_TEXT_DIM': '#5d6b78',
    'COLOR_ACCENT': '#1a9fff',
    'COLOR_ACCENT_HOVER': '#33a8ff',
    'COLOR_ACCENT_DARK': '#1173c4',
    'COLOR_ACCENT_INK': '#66c0f4',
    'COLOR_ACCENT_SOFT': '#1d3348',
    'COLOR_SUCCESS': '#beee11',
    'COLOR_SUCCESS_SOFT': '#3f5a1c',
    'COLOR_DISCOUNT_TEXT': '#a4d007',
    'COLOR_DANGER': '#ff7a7a',
    'COLOR_DANGER_SOFT': '#3d1a1f',
    'COLOR_WARNING': '#f5c451',
    'COLOR_WARNING_SOFT': '#3d3112',
    'COLOR_GOLD': '#f5c451',
    'COLOR_ON_ACCENT': '#ffffff',
    'COLOR_ROW_ALT': '#0b1118',
    'COLOR_TOOLTIP_BG': '#2a475e',
    'COLOR_TOOLTIP_TEXT': '#ffffff',
    'COLOR_HEADER': '#0b0f14',
    'COLOR_HEADER_LINE': '#070a0e',
    'COLOR_HEADER_ITEM_BG': '#192532',
    'COLOR_HEADER_MUTED': '#8f98a0',
    'COLOR_BAND': '#1b3348',
    'COLOR_BAND_MUTED': '#b8c8d6',
    'COLOR_INPUT_BG': '#0a1017',
    'COLOR_TABLE_HEADER': '#1b3348',
    'COLOR_TABLE_HEADER_TEXT': '#c6d4df',
    'COLOR_SELECTION_BG': '#24425e',
    'COLOR_SELECTION_TEXT': '#ffffff',
    'COLOR_SCROLL_HANDLE': '#2a475e',
    'COLOR_SCROLL_HANDLE_HOVER': '#66c0f4',
}

# Имена LIGHT / DARK сохранены для совместимости: 'light' — основная тема
# Steam, 'dark' — её более тёмный вариант Steam Dark.
LIGHT = STEAM
DARK = STEAM_DARK

# =========================================================
# РЕСУРСЫ (стрелка списков и галочка)
# =========================================================
ASSETS_DIR = os.path.join(APP_DIR, 'assets')


def _asset_url(name: str) -> str:
    """Путь к картинке для QSS (прямые слеши, в кавычках)."""
    path = os.path.join(ASSETS_DIR, name).replace('\\', '/')
    return f'url("{path}")'


_CHEVRON_RULE = ''
_CHECK_RULE = ''
_CHEVRON_FILE = os.path.join(ASSETS_DIR, 'chevron_down.png')
_CHECK_FILE = os.path.join(ASSETS_DIR, 'check.png')
if os.path.exists(_CHEVRON_FILE):
    _CHEVRON_RULE = 'image: ' + _asset_url('chevron_down.png') + ';'
if os.path.exists(_CHECK_FILE):
    _CHECK_RULE = 'image: ' + _asset_url('check.png') + ';'

_STYLE_TEMPLATE = """
QWidget {{
    color: {COLOR_TEXT};
    font-family: 'Segoe UI', 'Arial', sans-serif;
    font-size: 14px;
}}

QMainWindow, QDialog {{
    background-color: {COLOR_BG};
}}

QDialog#AuthDialog {{
    background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
        stop: 0 #223c54, stop: 0.40 {COLOR_BG}, stop: 1 {COLOR_HEADER_LINE});
}}

QLabel {{
    background-color: transparent;
}}

/* ========== ШАПКА ========== */
QFrame#HeaderBar {{
    background-color: {COLOR_HEADER};
    border: none;
    border-bottom: 1px solid {COLOR_HEADER_LINE};
}}

QFrame#HeaderDivider {{
    background-color: {COLOR_BORDER};
    border: none;
}}

QLabel#AppTitle {{
    color: #ffffff;
    font-size: 21px;
    font-weight: 800;
}}

QLabel#AppSubtitle {{
    color: {COLOR_HEADER_MUTED};
    font-size: 10px;
    font-weight: 600;
}}

QLabel#HeaderLabel {{
    color: {COLOR_HEADER_MUTED};
    font-size: 10px;
    font-weight: 700;
}}

QComboBox#HeaderCombo {{
    background-color: {COLOR_INPUT_BG};
    border: 1px solid {COLOR_BORDER};
    border-radius: 4px;
    padding: 4px 28px 4px 10px;
    color: {COLOR_TEXT};
    font-size: 13px;
    font-weight: 600;
}}

QComboBox#HeaderCombo:hover {{
    border-color: {COLOR_BORDER_STRONG};
    color: #ffffff;
}}

QComboBox#HeaderCombo:focus {{
    border-color: {COLOR_ACCENT_INK};
}}

QComboBox#HeaderCombo::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: center right;
    width: 26px;
    border: none;
    background: transparent;
}}

QComboBox#HeaderCombo::down-arrow {{
    {CHEVRON_RULE}
    width: 10px;
    height: 10px;
}}

QPushButton#UserChip {{
    background-color: {COLOR_HEADER_ITEM_BG};
    color: {COLOR_TEXT};
    border: 1px solid {COLOR_BORDER};
    border-radius: 18px;
    padding: 4px 14px 4px 6px;
    font-size: 13px;
    font-weight: 600;
    min-width: 0px;
    min-height: 0px;
    text-align: left;
}}

QPushButton#UserChip:hover {{
    background-color: {COLOR_ACCENT_SOFT};
    border-color: {COLOR_ACCENT_INK};
    color: #ffffff;
}}

QPushButton#UserChip:pressed {{
    background-color: {COLOR_ACCENT_DARK};
    border-color: {COLOR_ACCENT_DARK};
    color: #ffffff;
}}

/* ========== МЕНЮ ========== */
QMenuBar {{
    background-color: {COLOR_HEADER};
    border-bottom: 1px solid {COLOR_HEADER_LINE};
    padding: 2px;
}}

QMenuBar::item {{
    background: transparent;
    padding: 6px 14px;
}}

QMenuBar::item:selected {{
    background-color: {COLOR_ACCENT_SOFT};
}}

QMenu {{
    background-color: {COLOR_PANEL};
    color: {COLOR_TEXT};
    border: 1px solid {COLOR_BORDER_STRONG};
    padding: 6px;
}}

QMenu::item {{
    padding: 8px 26px 8px 14px;
    background: transparent;
    border-radius: 3px;
}}

QMenu::item:selected {{
    background-color: {COLOR_ACCENT_SOFT};
    color: #ffffff;
}}

QMenu::item:disabled {{
    color: {COLOR_TEXT_MUTED};
}}

QMenu::separator {{
    height: 1px;
    background: {COLOR_BORDER};
    margin: 6px 8px;
}}

/* ========== ВКЛАДКИ ========== */
QTabWidget {{
    background: transparent;
}}

QTabWidget::pane {{
    border: none;
    background-color: {COLOR_BG};
    top: 0px;
}}

QTabWidget#MainTabs {{
    background-color: {COLOR_HEADER};
}}

QTabWidget#MainTabs::pane {{
    border: none;
    background-color: {COLOR_BG};
    top: 0px;
}}

QTabWidget#MainTabs QTabBar {{
    background-color: {COLOR_HEADER};
    padding-left: 12px;
}}

QTabWidget#MainTabs QTabBar::tab {{
    background-color: transparent;
    color: {COLOR_TEXT_MUTED};
    padding: 10px 20px;
    margin: 0px 2px 0px 0px;
    border: none;
    border-bottom: 3px solid transparent;
    font-size: 13px;
    font-weight: 700;
    min-width: 140px;
}}

QTabWidget#MainTabs QTabBar::tab:hover {{
    color: #ffffff;
    background-color: rgba(102, 192, 244, 0.10);
}}

QTabWidget#MainTabs QTabBar::tab:selected {{
    color: #ffffff;
    background-color: {COLOR_BG};
    border-bottom: 3px solid {COLOR_ACCENT};
}}

QTabWidget#AdminTabs {{
    background: transparent;
}}

QTabWidget#AdminTabs::pane {{
    border: 1px solid {COLOR_BORDER};
    border-radius: 6px;
    background-color: {COLOR_PANEL};
    top: -1px;
}}

QTabWidget#AdminTabs QTabBar {{
    background: transparent;
}}

QTabWidget#AdminTabs QTabBar::tab {{
    background-color: transparent;
    color: {COLOR_TEXT_MUTED};
    padding: 8px 18px;
    margin-right: 4px;
    border: 1px solid transparent;
    border-top-left-radius: 5px;
    border-top-right-radius: 5px;
    font-size: 13px;
    font-weight: 700;
    min-width: 104px;
}}

QTabWidget#AdminTabs QTabBar::tab:hover {{
    color: {COLOR_TEXT};
    background-color: {COLOR_PANEL_ALT};
}}

QTabWidget#AdminTabs QTabBar::tab:selected {{
    color: #ffffff;
    background-color: {COLOR_PANEL};
    border: 1px solid {COLOR_BORDER};
    border-top: 2px solid {COLOR_ACCENT};
    border-bottom-color: {COLOR_PANEL};
}}

/* ========== КНОПКИ ========== */
QPushButton {{
    background-color: {COLOR_ACCENT};
    color: #ffffff;
    border: 1px solid {COLOR_ACCENT};
    padding: 8px 20px;
    border-radius: 4px;
    font-weight: 700;
    min-width: 90px;
    min-height: 20px;
}}

QPushButton:hover {{
    background-color: {COLOR_ACCENT_HOVER};
    border-color: {COLOR_ACCENT_HOVER};
}}

QPushButton:pressed {{
    background-color: {COLOR_ACCENT_DARK};
    border-color: {COLOR_ACCENT_DARK};
}}

QPushButton:focus {{
    border-color: {COLOR_ACCENT_INK};
}}

QPushButton:disabled {{
    background-color: {COLOR_PANEL_ALT};
    color: {COLOR_TEXT_DIM};
    border-color: {COLOR_BORDER};
}}

QPushButton[secondary="true"] {{
    background-color: transparent;
    color: {COLOR_ACCENT_INK};
    border: 1px solid {COLOR_BORDER_STRONG};
}}

QPushButton[secondary="true"]:hover {{
    background-color: {COLOR_ACCENT_SOFT};
    color: #ffffff;
    border-color: {COLOR_ACCENT_INK};
}}

QPushButton[secondary="true"]:pressed {{
    background-color: {COLOR_ACCENT_DARK};
    color: #ffffff;
    border-color: {COLOR_ACCENT_DARK};
}}

QPushButton[secondary="true"]:checked {{
    background-color: {COLOR_ACCENT_SOFT};
    color: #ffffff;
    border-color: {COLOR_ACCENT_INK};
}}

QPushButton[secondary="true"]:disabled {{
    background-color: transparent;
    color: {COLOR_TEXT_DIM};
    border-color: {COLOR_BORDER};
}}

QPushButton[danger="true"] {{
    background-color: transparent;
    color: {COLOR_DANGER};
    border: 1px solid #8a4444;
}}

QPushButton[danger="true"]:hover {{
    background-color: {COLOR_DANGER_SOFT};
    color: #ffffff;
    border-color: {COLOR_DANGER};
}}

QPushButton[danger="true"]:disabled {{
    background-color: transparent;
    color: {COLOR_TEXT_DIM};
    border-color: {COLOR_BORDER};
}}

/* ========== ПОЛЯ ВВОДА ========== */
QLineEdit, QTextEdit, QPlainTextEdit, QTextBrowser,
QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox {{
    background-color: {COLOR_INPUT_BG};
    border: 1px solid {COLOR_BORDER_STRONG};
    border-radius: 4px;
    padding: 8px 12px;
    color: {COLOR_TEXT};
    selection-background-color: {COLOR_ACCENT};
    selection-color: #ffffff;
}}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QTextBrowser:focus,
QComboBox:focus, QDateEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
    border: 2px solid {COLOR_ACCENT_INK};
    padding: 7px 11px;
}}

QLineEdit:disabled, QComboBox:disabled, QDateEdit:disabled,
QTextEdit:disabled {{
    background-color: {COLOR_PANEL_ALT};
    color: {COLOR_TEXT_DIM};
}}

QComboBox::drop-down, QDateEdit::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: center right;
    width: 28px;
    border: none;
    background: transparent;
}}

QComboBox::down-arrow, QDateEdit::down-arrow {{
    {CHEVRON_RULE}
    width: 12px;
    height: 12px;
}}

/* У самого QComboBox подсветка должна быть мягкой: попап наследует
   палитру родительского списка. */
QComboBox {{
    selection-background-color: {COLOR_ACCENT_SOFT};
    selection-color: #ffffff;
}}

QComboBox QLineEdit {{
    background-color: transparent;
    border: none;
    padding: 0px;
    color: {COLOR_TEXT};
}}

/* Выпадающий список QComboBox не должен оставаться белым,
   как стандартный виджет Windows. */
QComboBox QAbstractItemView {{
    background-color: {COLOR_PANEL};
    color: {COLOR_TEXT};
    border: 1px solid {COLOR_BORDER_STRONG};
    outline: 0;
    padding: 4px;
    selection-background-color: {COLOR_ACCENT_SOFT};
    selection-color: #ffffff;
}}

/* Контейнер попапа — отдельное окно; без правила у него остаётся
   светлая системная рамка. */
QComboBoxPrivateContainer {{
    background-color: {COLOR_PANEL};
    border: 1px solid {COLOR_BORDER_STRONG};
}}

QComboBoxPrivateScroller {{
    background-color: {COLOR_PANEL};
    color: {COLOR_ACCENT_INK};
}}

QComboBox QAbstractItemView::item {{
    padding: 6px 10px;
    color: {COLOR_TEXT};
}}

QComboBox QAbstractItemView::item:selected {{
    background-color: {COLOR_ACCENT_SOFT};
    color: #ffffff;
}}

/* ========== ТАБЛИЦЫ ========== */
QTableWidget, QTableView {{
    background-color: {COLOR_PANEL};
    alternate-background-color: {COLOR_ROW_ALT};
    border: 1px solid {COLOR_BORDER};
    border-radius: 6px;
    gridline-color: {COLOR_BORDER};
    color: {COLOR_TEXT};
    selection-background-color: {COLOR_SELECTION_BG};
    selection-color: {COLOR_SELECTION_TEXT};
    outline: 0;
}}

QTableWidget::item, QTableView::item {{
    padding: 6px 8px;
    border: none;
}}

QTableWidget::item:selected, QTableView::item:selected {{
    background-color: {COLOR_SELECTION_BG};
    color: {COLOR_SELECTION_TEXT};
}}

QHeaderView {{
    background-color: transparent;
    border: none;
}}

QHeaderView::section {{
    background-color: {COLOR_TABLE_HEADER};
    color: {COLOR_TABLE_HEADER_TEXT};
    padding: 9px 10px;
    border: none;
    border-right: 1px solid {COLOR_BORDER};
    border-bottom: 1px solid {COLOR_BORDER};
    font-size: 13px;
    font-weight: 700;
}}

QHeaderView::section:last {{
    border-right: none;
}}

/* Компактные таблицы библиотеки и админ-панели: на 1024×768
   названию и жанрам остаётся больше места. */
QTableWidget#LibraryTable::item, QTableWidget#AdminTable::item {{
    padding-left: 6px;
    padding-right: 6px;
}}

QTableWidget#LibraryTable QHeaderView::section,
QTableWidget#AdminTable QHeaderView::section {{
    padding-left: 6px;
    padding-right: 6px;
}}

QTableCornerButton::section {{
    background-color: {COLOR_TABLE_HEADER};
    border: none;
    border-bottom: 1px solid {COLOR_BORDER};
}}

/* ========== КАРТОЧКИ, ПАНЕЛИ, ПОЛОСЫ ========== */
QFrame#Card, QFrame#StatCard, QFrame#Panel {{
    background-color: {COLOR_PANEL};
    border: 1px solid {COLOR_BORDER};
    border-radius: 6px;
}}

QFrame#StatCard {{
    background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
        stop: 0 {COLOR_PANEL_ALT}, stop: 0.55 {COLOR_PANEL}, stop: 1 {COLOR_PANEL});
    border: 1px solid {COLOR_BORDER};
    border-top: 3px solid {COLOR_ACCENT};
}}

QFrame#FilterBar {{
    background-color: {COLOR_PANEL};
    border: 1px solid {COLOR_BORDER};
    border-radius: 6px;
}}

QFrame#EmptyState {{
    background-color: {COLOR_PANEL};
    border: 1px solid {COLOR_BORDER};
    border-radius: 6px;
}}

QFrame#AuthCard {{
    background-color: {COLOR_PANEL};
    border: 1px solid {COLOR_BORDER};
    border-top: 3px solid {COLOR_ACCENT};
    border-radius: 8px;
}}

QFrame#Band {{
    background-color: {COLOR_BAND};
    border: none;
    border-radius: 4px;
}}

QFrame#Divider {{
    background-color: {COLOR_BORDER};
    border: none;
    max-height: 1px;
}}

QLabel#BandTitle {{
    color: #ffffff;
    font-size: 12px;
    font-weight: 800;
}}

QLabel#BandMuted {{
    color: {COLOR_BAND_MUTED};
    font-size: 12px;
}}

QLabel#PlaceholderText {{
    font-size: 14px;
    color: {COLOR_TEXT_MUTED};
}}

QLabel#SectionTitle {{
    font-size: 17px;
    font-weight: 700;
    color: #ffffff;
}}

QLabel#AppTitle {{
    color: #ffffff;
    font-size: 21px;
    font-weight: 800;
}}

QLabel#BrandTitle {{
    color: #ffffff;
    font-size: 28px;
    font-weight: 800;
}}

QLabel#AuthSubtitle {{
    color: {COLOR_TEXT_MUTED};
    font-size: 11px;
    font-weight: 600;
}}

QLabel#DialogTitle {{
    color: {COLOR_ACCENT_INK};
    font-size: 20px;
    font-weight: 700;
}}

QLabel#EntityTitle {{
    font-size: 24px;
    font-weight: 700;
    color: #ffffff;
}}

QLabel#PriceValue {{
    font-size: 26px;
    font-weight: 700;
    color: {COLOR_SUCCESS};
}}

QLabel#StatValue {{
    font-size: 26px;
    font-weight: 700;
    color: #ffffff;
}}

QLabel#StatCaption {{
    font-size: 12px;
    color: {COLOR_TEXT_MUTED};
}}

QLabel#EmptyTitle {{
    font-size: 18px;
    font-weight: 700;
    color: #ffffff;
}}

QLabel#EmptyHint {{
    font-size: 13px;
    color: {COLOR_TEXT_MUTED};
}}

QLabel#FilterLabel {{
    color: {COLOR_TEXT_MUTED};
    font-size: 13px;
}}

QLabel#Kicker {{
    color: {COLOR_ACCENT_INK};
    font-size: 11px;
    font-weight: 700;
}}

QLabel#SourceBadge {{
    background-color: transparent;
    color: {COLOR_TEXT_MUTED};
    border: 1px solid {COLOR_BORDER};
    border-radius: 10px;
    padding: 3px 10px;
    font-size: 11px;
    font-weight: 600;
}}

QLabel#CountPill {{
    background-color: {COLOR_ACCENT_SOFT};
    color: {COLOR_ACCENT_INK};
    border-radius: 9px;
    padding: 2px 10px;
    font-size: 11px;
    font-weight: 700;
}}

QLabel#Muted {{
    color: {COLOR_TEXT_MUTED};
}}

QLabel#Dim {{
    color: {COLOR_TEXT_DIM};
}}

QLabel#ErrorText {{
    color: {COLOR_DANGER};
    font-weight: 600;
}}

QLabel#SuccessText {{
    color: {COLOR_DISCOUNT_TEXT};
    font-weight: 600;
}}

QLabel#Badge {{
    background-color: {COLOR_ACCENT_SOFT};
    color: {COLOR_ACCENT_INK};
    border-radius: 3px;
    padding: 3px 9px;
    font-size: 11px;
    font-weight: 700;
}}

QLabel#DiscountBadge {{
    background-color: {COLOR_SUCCESS_SOFT};
    color: {COLOR_SUCCESS};
    border-radius: 3px;
    padding: 4px 10px;
    font-size: 13px;
    font-weight: 800;
}}

/* ========== ГРУППЫ ========== */
QGroupBox {{
    border: 1px solid {COLOR_BORDER};
    border-radius: 6px;
    margin-top: 14px;
    padding: 14px 12px 12px 12px;
    font-weight: 700;
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 12px;
    padding: 0 6px;
    color: {COLOR_TEXT_MUTED};
}}

/* ========== СПИСКИ И ЧЕКБОКСЫ ========== */
QListWidget {{
    background-color: {COLOR_INPUT_BG};
    border: 1px solid {COLOR_BORDER_STRONG};
    border-radius: 4px;
    padding: 4px;
    outline: 0;
}}

QListWidget::item {{
    padding: 7px 9px;
    border-radius: 3px;
    color: {COLOR_TEXT};
}}

QListWidget::item:hover {{
    background-color: {COLOR_PANEL_HOVER};
}}

QListWidget::item:selected {{
    background-color: {COLOR_ACCENT_SOFT};
    color: #ffffff;
}}

QListWidget::indicator, QCheckBox::indicator {{
    width: 15px;
    height: 15px;
    border: 1px solid {COLOR_BORDER_STRONG};
    border-radius: 3px;
    background-color: {COLOR_PANEL};
}}

QListWidget::indicator:checked, QCheckBox::indicator:checked {{
    background-color: {COLOR_ACCENT};
    border-color: {COLOR_ACCENT};
    {CHECK_RULE}
}}

QCheckBox {{
    spacing: 8px;
    background: transparent;
    color: {COLOR_TEXT};
}}

/* ========== СКРОЛЛБАРЫ ========== */
QScrollBar:vertical {{
    background: transparent;
    width: 12px;
    margin: 2px;
}}

QScrollBar::handle:vertical {{
    background: {COLOR_SCROLL_HANDLE};
    border-radius: 4px;
    min-height: 30px;
}}

QScrollBar::handle:vertical:hover {{
    background: {COLOR_SCROLL_HANDLE_HOVER};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}

QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: transparent;
}}

QScrollBar:horizontal {{
    background: transparent;
    height: 12px;
    margin: 2px;
}}

QScrollBar::handle:horizontal {{
    background: {COLOR_SCROLL_HANDLE};
    border-radius: 4px;
    min-width: 30px;
}}

QScrollBar::handle:horizontal:hover {{
    background: {COLOR_SCROLL_HANDLE_HOVER};
}}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0;
}}

QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
    background: transparent;
}}

/* ========== СТАТУС-БАР ========== */
QStatusBar {{
    background-color: {COLOR_HEADER};
    color: {COLOR_TEXT_MUTED};
    border-top: 1px solid {COLOR_HEADER_LINE};
    padding: 4px 12px;
    font-size: 12px;
}}

QStatusBar::item {{
    border: none;
}}

/* ========== ПРОЧЕЕ ========== */
QMessageBox {{
    background-color: {COLOR_PANEL};
}}

QMessageBox QLabel {{
    color: {COLOR_TEXT};
}}

QMessageBox QPushButton {{
    min-width: 86px;
}}

QSplitter::handle {{
    background-color: transparent;
}}

QSplitter::handle:horizontal {{
    width: 8px;
}}

QToolTip {{
    background-color: {COLOR_TOOLTIP_BG};
    color: {COLOR_TOOLTIP_TEXT};
    border: 1px solid {COLOR_BORDER_STRONG};
    padding: 6px 8px;
}}

QScrollArea {{
    background: transparent;
    border: none;
}}

QScrollArea > QWidget > QWidget {{
    background: transparent;
}}

QCalendarWidget QAbstractItemView {{
    background-color: {COLOR_PANEL};
    color: {COLOR_TEXT};
    selection-background-color: {COLOR_ACCENT};
    selection-color: #ffffff;
}}

QCalendarWidget QToolButton {{
    background-color: transparent;
    color: {COLOR_TEXT};
    border: none;
    padding: 4px;
}}

QCalendarWidget QToolButton:hover {{
    background-color: {COLOR_ACCENT_SOFT};
}}
"""


def _build(template: str, palette: dict) -> str:
    return template.format(
        CHEVRON_RULE=_CHEVRON_RULE,
        CHECK_RULE=_CHECK_RULE,
        **palette,
    )


def build_style(palette: dict) -> str:
    """Собирает QSS из шаблона и палитры."""
    return _build(_STYLE_TEMPLATE, palette)


def get_palette(theme: str = 'light') -> dict:
    """Возвращает палитру темы 'light' (Steam) или 'dark' (Steam Dark)."""
    return DARK if theme == 'dark' else LIGHT


APP_STYLE = build_style(LIGHT)
DARK_STYLE = build_style(DARK)


def get_style(theme: str = 'light') -> str:
    """Возвращает QSS для темы 'light' (Steam) или 'dark' (Steam Dark)."""
    return DARK_STYLE if theme == 'dark' else APP_STYLE
