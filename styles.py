"""
Темы оформления приложения: светлая (по умолчанию) и тёмная.

Единая палитра и стили для всех окон и диалогов. Тема переключается
в меню пользователя, выбор сохраняется в настройках Qt.
"""

# =========================================================
# ПАЛИТРЫ
# =========================================================
LIGHT = {
    'COLOR_BG': '#f3f5f9',
    'COLOR_PANEL': '#ffffff',
    'COLOR_PANEL_ALT': '#eef2f7',
    'COLOR_PANEL_HOVER': '#e2e8f0',
    'COLOR_BORDER': '#d6dde8',
    'COLOR_BORDER_STRONG': '#b8c4d4',
    'COLOR_TEXT': '#1f2937',
    'COLOR_TEXT_MUTED': '#64748b',
    'COLOR_TEXT_DIM': '#94a3b8',
    'COLOR_ACCENT': '#2563eb',
    'COLOR_ACCENT_HOVER': '#1d4ed8',
    'COLOR_ACCENT_DARK': '#1e40af',
    'COLOR_ACCENT_INK': '#1e40af',
    'COLOR_ACCENT_SOFT': '#dbeafe',
    'COLOR_SUCCESS': '#15803d',
    'COLOR_SUCCESS_SOFT': '#dcfce7',
    'COLOR_DANGER': '#dc2626',
    'COLOR_DANGER_SOFT': '#fee2e2',
    'COLOR_WARNING': '#b45309',
    'COLOR_WARNING_SOFT': '#fef3c7',
    'COLOR_GOLD': '#b8860b',
    'COLOR_ON_ACCENT': '#ffffff',
    'COLOR_ROW_ALT': '#f8fafc',
    'COLOR_TOOLTIP_BG': '#1f2937',
    'COLOR_TOOLTIP_TEXT': '#ffffff',
}

DARK = {
    'COLOR_BG': '#0f172a',
    'COLOR_PANEL': '#1e293b',
    'COLOR_PANEL_ALT': '#273449',
    'COLOR_PANEL_HOVER': '#334155',
    'COLOR_BORDER': '#334155',
    'COLOR_BORDER_STRONG': '#475569',
    'COLOR_TEXT': '#e2e8f0',
    'COLOR_TEXT_MUTED': '#94a3b8',
    'COLOR_TEXT_DIM': '#64748b',
    'COLOR_ACCENT': '#3b82f6',
    'COLOR_ACCENT_HOVER': '#60a5fa',
    'COLOR_ACCENT_DARK': '#1d4ed8',
    'COLOR_ACCENT_INK': '#bfdbfe',
    'COLOR_ACCENT_SOFT': '#1e3a5f',
    'COLOR_SUCCESS': '#4ade80',
    'COLOR_SUCCESS_SOFT': '#14532d',
    'COLOR_DANGER': '#f87171',
    'COLOR_DANGER_SOFT': '#7f1d1d',
    'COLOR_WARNING': '#fbbf24',
    'COLOR_WARNING_SOFT': '#78350f',
    'COLOR_GOLD': '#facc15',
    'COLOR_ON_ACCENT': '#ffffff',
    'COLOR_ROW_ALT': '#172033',
    'COLOR_TOOLTIP_BG': '#e2e8f0',
    'COLOR_TOOLTIP_TEXT': '#0f172a',
}

_STYLE_TEMPLATE = """
QWidget {{
    background-color: {COLOR_BG};
    color: {COLOR_TEXT};
    font-family: 'Segoe UI', 'Arial', sans-serif;
    font-size: 14px;
}}

QMainWindow, QDialog {{
    background-color: {COLOR_BG};
}}

/* ========== МЕНЮ ========== */
QMenuBar {{
    background-color: {COLOR_PANEL};
    border-bottom: 1px solid {COLOR_BORDER};
    padding: 2px;
}}

QMenuBar::item {{
    background: transparent;
    padding: 6px 14px;
    border-radius: 4px;
}}

QMenuBar::item:selected {{
    background-color: {COLOR_PANEL_ALT};
}}

QMenu {{
    background-color: {COLOR_PANEL};
    border: 1px solid {COLOR_BORDER};
    border-radius: 8px;
    padding: 6px;
}}

QMenu::item {{
    padding: 8px 26px;
    border-radius: 5px;
}}

QMenu::item:selected {{
    background-color: {COLOR_ACCENT_SOFT};
    color: {COLOR_ACCENT_INK};
}}

QMenu::separator {{
    height: 1px;
    background: {COLOR_BORDER};
    margin: 6px 8px;
}}

/* ========== ВКЛАДКИ ========== */
QTabWidget::pane {{
    border: 1px solid {COLOR_BORDER};
    border-radius: 8px;
    background-color: {COLOR_PANEL};
    top: -1px;
}}

QTabBar {{
    background: transparent;
    qproperty-drawBase: 0;
}}

QTabBar::tab {{
    background-color: transparent;
    color: {COLOR_TEXT_MUTED};
    padding: 10px 18px;
    margin-right: 4px;
    border: 1px solid transparent;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-weight: 500;
}}

QTabBar::tab:hover {{
    background-color: {COLOR_PANEL_ALT};
    color: {COLOR_TEXT};
}}

QTabBar::tab:selected {{
    background-color: {COLOR_PANEL};
    color: {COLOR_ACCENT};
    border: 1px solid {COLOR_BORDER};
    border-bottom-color: {COLOR_PANEL};
}}

/* ========== КНОПКИ ========== */
QPushButton {{
    background-color: {COLOR_ACCENT};
    color: {COLOR_ON_ACCENT};
    border: none;
    padding: 9px 20px;
    border-radius: 7px;
    font-weight: 600;
    min-width: 90px;
    min-height: 20px;
}}

QPushButton:hover {{
    background-color: {COLOR_ACCENT_HOVER};
}}

QPushButton:pressed {{
    background-color: {COLOR_ACCENT_DARK};
}}

QPushButton:disabled {{
    background-color: {COLOR_PANEL_ALT};
    color: {COLOR_TEXT_DIM};
}}

QPushButton[secondary="true"] {{
    background-color: {COLOR_PANEL};
    color: {COLOR_ACCENT};
    border: 1px solid {COLOR_ACCENT};
}}

QPushButton[secondary="true"]:hover {{
    background-color: {COLOR_ACCENT_SOFT};
}}

QPushButton[secondary="true"]:checked {{
    background-color: {COLOR_ACCENT_SOFT};
    color: {COLOR_ACCENT_INK};
    border-color: {COLOR_ACCENT};
}}

QPushButton[secondary="true"]:disabled {{
    background-color: {COLOR_PANEL_ALT};
    color: {COLOR_TEXT_DIM};
    border-color: {COLOR_BORDER};
}}

QPushButton[danger="true"] {{
    background-color: {COLOR_PANEL};
    color: {COLOR_DANGER};
    border: 1px solid {COLOR_DANGER};
}}

QPushButton[danger="true"]:hover {{
    background-color: {COLOR_DANGER_SOFT};
}}

/* ========== ПОЛЯ ВВОДА ========== */
QLineEdit, QTextEdit, QPlainTextEdit, QTextBrowser,
QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox {{
    background-color: {COLOR_PANEL};
    border: 1px solid {COLOR_BORDER_STRONG};
    border-radius: 7px;
    padding: 8px 12px;
    color: {COLOR_TEXT};
    selection-background-color: {COLOR_ACCENT};
    selection-color: {COLOR_ON_ACCENT};
}}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QTextBrowser:focus,
QComboBox:focus, QDateEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
    border: 2px solid {COLOR_ACCENT};
    padding: 7px 11px;
}}

QLineEdit:disabled, QComboBox:disabled, QDateEdit:disabled {{
    background-color: {COLOR_PANEL_ALT};
    color: {COLOR_TEXT_DIM};
}}

QComboBox::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: center right;
    width: 28px;
    border: none;
    background: transparent;
}}

QDateEdit::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: center right;
    width: 28px;
    border: none;
    background: transparent;
}}

/* У самого QComboBox подсветка должна быть мягкой: попап наследует
   палитру родительского списка. */
QComboBox {{
    selection-background-color: {COLOR_ACCENT_SOFT};
    selection-color: {COLOR_ACCENT_INK};
}}

/* Выпадающий список QComboBox: в тёмной теме он не должен оставаться
   белым, как стандартный виджет Windows. */
QComboBox QAbstractItemView {{
    background-color: {COLOR_PANEL};
    color: {COLOR_TEXT};
    border: 1px solid {COLOR_BORDER_STRONG};
    outline: 0;
    selection-background-color: {COLOR_ACCENT_SOFT};
    selection-color: {COLOR_ACCENT_INK};
}}

/* Контейнер попапа — отдельное окно; без правила у него остаётся
   светлая системная рамка. */
QComboBoxPrivateContainer {{
    background-color: {COLOR_PANEL};
    border: 1px solid {COLOR_BORDER_STRONG};
}}

QComboBox QAbstractItemView::item:selected {{
    background-color: {COLOR_ACCENT_SOFT};
    color: {COLOR_ACCENT_INK};
}}

QComboBox QAbstractItemView QScrollBar:vertical {{
    background: {COLOR_PANEL};
    width: 10px;
    margin: 0;
}}

QComboBox QAbstractItemView QScrollBar::add-line:vertical,
QComboBox QAbstractItemView QScrollBar::sub-line:vertical {{
    height: 0;
}}

QComboBox QAbstractItemView QScrollBar::add-page:vertical,
QComboBox QAbstractItemView QScrollBar::sub-page:vertical {{
    background: transparent;
}}

/* ========== ТАБЛИЦЫ ========== */
QTableWidget, QTableView {{
    background-color: {COLOR_PANEL};
    alternate-background-color: {COLOR_ROW_ALT};
    border: 1px solid {COLOR_BORDER};
    border-radius: 8px;
    gridline-color: {COLOR_BORDER};
    color: {COLOR_TEXT};
    selection-background-color: {COLOR_ACCENT_SOFT};
    selection-color: {COLOR_TEXT};
}}

QTableWidget::item, QTableView::item {{
    padding: 7px;
}}

QHeaderView::section {{
    background-color: {COLOR_PANEL_ALT};
    color: {COLOR_TEXT_MUTED};
    padding: 9px 10px;
    border: none;
    border-bottom: 1px solid {COLOR_BORDER_STRONG};
    font-weight: 700;
}}

QTableCornerButton::section {{
    background-color: {COLOR_PANEL_ALT};
    border: none;
}}

/* ========== КАРТОЧКИ И ПАНЕЛИ ========== */
QFrame#Card, QFrame#StatCard, QFrame#Panel {{
    background-color: {COLOR_PANEL};
    border: 1px solid {COLOR_BORDER};
    border-radius: 10px;
}}

QFrame#StatCard {{
    border-top: 3px solid {COLOR_ACCENT};
}}

QLabel#PlaceholderText {{
    font-size: 15px;
    color: {COLOR_TEXT_MUTED};
    font-style: italic;
}}

QLabel#SectionTitle {{
    font-size: 16px;
    font-weight: 700;
    color: {COLOR_TEXT};
}}

QLabel#AppTitle {{
    color: {COLOR_ACCENT_INK};
    font-size: 22px;
    font-weight: 700;
}}

QLabel#BrandTitle {{
    color: {COLOR_ACCENT};
    font-size: 30px;
    font-weight: 700;
}}

QLabel#DialogTitle {{
    color: {COLOR_ACCENT};
    font-size: 20px;
    font-weight: 700;
}}

QFrame#Divider {{
    color: {COLOR_BORDER};
}}

QLabel#EntityTitle {{
    font-size: 22px;
    font-weight: 700;
    color: {COLOR_TEXT};
}}

QLabel#Muted {{
    color: {COLOR_TEXT_MUTED};
}}

QLabel#Dim {{
    color: {COLOR_TEXT_DIM};
}}

QLabel#PriceValue {{
    font-size: 20px;
    font-weight: 700;
    color: {COLOR_SUCCESS};
}}

QLabel#StatValue {{
    font-size: 26px;
    font-weight: 700;
    color: {COLOR_ACCENT};
}}

QLabel#StatCaption {{
    font-size: 12px;
    color: {COLOR_TEXT_MUTED};
}}

QLabel#ErrorText {{
    color: {COLOR_DANGER};
}}

QLabel#SuccessText {{
    color: {COLOR_SUCCESS};
    font-weight: 600;
}}

QLabel#Badge {{
    background-color: {COLOR_ACCENT_SOFT};
    color: {COLOR_ACCENT_INK};
    border-radius: 9px;
    padding: 3px 10px;
    font-size: 12px;
    font-weight: 600;
}}

/* ========== ГРУППЫ ========== */
QGroupBox {{
    border: 1px solid {COLOR_BORDER};
    border-radius: 8px;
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
    background-color: {COLOR_PANEL};
    border: 1px solid {COLOR_BORDER};
    border-radius: 8px;
    padding: 4px;
    outline: 0;
}}

QListWidget::item {{
    padding: 8px 10px;
    border-radius: 5px;
}}

QListWidget::item:hover {{
    background-color: {COLOR_PANEL_ALT};
}}

QListWidget::item:selected {{
    background-color: {COLOR_ACCENT_SOFT};
    color: {COLOR_ACCENT_INK};
}}

QCheckBox {{
    spacing: 8px;
}}

QCheckBox::indicator {{
    width: 17px;
    height: 17px;
    border: 1px solid {COLOR_BORDER_STRONG};
    border-radius: 4px;
    background: {COLOR_PANEL};
}}

QCheckBox::indicator:checked {{
    background-color: {COLOR_ACCENT};
    border-color: {COLOR_ACCENT};
}}

/* ========== СКРОЛЛБАРЫ ========== */
QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 0;
}}

QScrollBar::handle:vertical {{
    background: {COLOR_BORDER_STRONG};
    border-radius: 5px;
    min-height: 30px;
}}

QScrollBar::handle:vertical:hover {{
    background: {COLOR_TEXT_DIM};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}

QScrollBar:horizontal {{
    background: transparent;
    height: 10px;
}}

QScrollBar::handle:horizontal {{
    background: {COLOR_BORDER_STRONG};
    border-radius: 5px;
    min-width: 30px;
}}

QScrollBar::handle:horizontal:hover {{
    background: {COLOR_TEXT_DIM};
}}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0;
}}

/* ========== СТАТУС-БАР ========== */
QStatusBar {{
    background-color: {COLOR_PANEL};
    color: {COLOR_TEXT_MUTED};
    border-top: 1px solid {COLOR_BORDER};
    padding: 3px 8px;
}}

QStatusBar::item {{
    border: none;
}}

/* ========== ПРОЧЕЕ ========== */
QMessageBox {{
    background-color: {COLOR_PANEL};
}}

QSplitter::handle {{
    background-color: {COLOR_BORDER};
}}

QSplitter::handle:horizontal {{
    width: 4px;
}}

QToolTip {{
    background-color: {COLOR_TOOLTIP_BG};
    color: {COLOR_TOOLTIP_TEXT};
    border: none;
    padding: 6px 8px;
    border-radius: 4px;
}}

QScrollArea {{
    background-color: {COLOR_BG};
    border: none;
}}
"""


def build_style(palette: dict) -> str:
    """Собирает QSS из шаблона и палитры."""
    return _STYLE_TEMPLATE.format(**palette)


APP_STYLE = build_style(LIGHT)
DARK_STYLE = build_style(DARK)


def get_style(theme: str = 'light') -> str:
    """Возвращает QSS для темы 'light' или 'dark'."""
    return DARK_STYLE if theme == 'dark' else APP_STYLE
