"""
Собственный знак «паровой машины» (SteamMark) для PyQt5.

Не копия логотипа Steam: большое кольцо, шатун под 45° и малое колесо.
Тот же знак, что и в мобильном проекте sp-steam-library-mobile:
используется в шапке, на экране входа, в пустых состояниях, в иконке
приложения и в качестве водяного знака.
"""
from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import (
    QColor,
    QFont,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
    QTransform,
)
from PyQt5.QtWidgets import QLabel

MARK_COLOR = '#C6D4DF'
MARK_ACCENT = '#66C0F4'

_icon_cache = None


def _mark_geometry(size: float):
    """Пути знака и прямоугольник малого колеса для квадрата size×size."""
    m = float(size)

    # Большое кольцо: внешний диаметр 54%, толщина 11%, левый нижний угол.
    outer = QRectF(0.06 * m, 0.40 * m, 0.54 * m, 0.54 * m)
    thickness = 0.11 * m
    inner = outer.adjusted(thickness, thickness, -thickness, -thickness)
    ring = QPainterPath()
    ring.setFillRule(Qt.OddEvenFill)
    ring.addEllipse(outer)
    ring.addEllipse(inner)

    # Шатун: 38% × 11% с центром (63.5%, 36%), повёрнут на -45°.
    bar_w = 0.38 * m
    bar_h = 0.11 * m
    bar = QPainterPath()
    bar.addRoundedRect(
        QRectF(-bar_w / 2.0, -bar_h / 2.0, bar_w, bar_h),
        bar_h / 2.0,
        bar_h / 2.0,
    )
    transform = QTransform()
    transform.translate(0.635 * m, 0.36 * m)
    transform.rotate(-45)
    bar = transform.map(bar)

    # Малое колесо: 24% в правом верхнем углу.
    dot = QRectF(0.72 * m, 0.04 * m, 0.24 * m, 0.24 * m)
    return ring, bar, dot


def draw_mark(painter: QPainter, size: float, color: QColor,
              accent: QColor = None):
    """Рисует знак в квадрате size×size (кольцо, шатун поверх, колесо)."""
    ring, bar, dot = _mark_geometry(size)
    painter.save()
    painter.setRenderHint(QPainter.Antialiasing, True)
    painter.setPen(Qt.NoPen)
    painter.setBrush(color)
    painter.drawPath(ring)
    painter.drawPath(bar)
    painter.setBrush(accent or color)
    painter.drawEllipse(dot)
    painter.restore()


def mark_pixmap(size: int = 32, color: str = MARK_COLOR,
                accent: str = None, scale: float = 3.0) -> QPixmap:
    """Возвращает прозрачный QPixmap со знаком (чёткий на HiDPI)."""
    side = max(1, int(round(size * scale)))
    pixmap = QPixmap(side, side)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    draw_mark(
        painter,
        float(side),
        QColor(color),
        QColor(accent) if accent else None,
    )
    painter.end()
    pixmap.setDevicePixelRatio(scale)
    return pixmap


def make_mark_label(size: int = 28, color: str = MARK_COLOR,
                    accent: str = None, object_name: str = 'SteamMark') -> QLabel:
    """QLabel с собственным знаком (для шапки, полос и пустых состояний)."""
    label = QLabel()
    label.setObjectName(object_name)
    label.setFixedSize(size, size)
    label.setPixmap(mark_pixmap(size, color, accent))
    label.setAttribute(Qt.WA_TranslucentBackground, True)
    return label


def mark_watermark_label(size: int = 64, color: str = '#c6d4df',
                         accent: str = None, opacity: float = 0.9) -> QLabel:
    """Крупный знак для пустых состояний (с заданной прозрачностью)."""
    label = QLabel()
    label.setObjectName('SteamMarkWatermark')
    label.setAlignment(Qt.AlignCenter)
    label.setFixedSize(size, size)
    pixmap = mark_pixmap(size, color, accent)
    if 0 <= opacity < 1:
        faded = QPixmap(pixmap.size())
        faded.fill(Qt.transparent)
        painter = QPainter(faded)
        painter.setOpacity(opacity)
        painter.drawPixmap(0, 0, pixmap)
        painter.end()
        faded.setDevicePixelRatio(pixmap.devicePixelRatio())
        pixmap = faded
    label.setPixmap(pixmap)
    label.setAttribute(Qt.WA_TranslucentBackground, True)
    return label


def avatar_pixmap(username: str, size: int = 28, scale: float = 3.0) -> QPixmap:
    """Круглый аватар с первой буквой логина для шапки пользователя."""
    side = max(1, int(round(size * scale)))
    pixmap = QPixmap(side, side)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing, True)

    inset = side * 0.055
    circle = QRectF(inset, inset, side - 2 * inset, side - 2 * inset)
    gradient = QLinearGradient(circle.topLeft(), circle.bottomRight())
    gradient.setColorAt(0.0, QColor('#2f587b'))
    gradient.setColorAt(1.0, QColor('#1b3148'))
    painter.setBrush(gradient)
    painter.setPen(QPen(QColor(MARK_ACCENT), max(1.5, side * 0.05)))
    painter.drawEllipse(circle)

    letter = (username or '?').strip()[:1].upper() or '?'
    font = QFont('Segoe UI')
    font.setPixelSize(max(8, int(side * 0.46)))
    font.setBold(True)
    painter.setFont(font)
    painter.setPen(QColor('#ffffff'))
    painter.drawText(circle, Qt.AlignCenter, letter)
    painter.end()
    pixmap.setDevicePixelRatio(scale)
    return pixmap


def avatar_icon(username: str, size: int = 28) -> QIcon:
    """Иконка аватара для кнопки пользователя."""
    icon = QIcon()
    icon.addPixmap(avatar_pixmap(username, size, scale=3.0))
    return icon


def icon_pixmap(size: int = 256) -> QPixmap:
    """Иконка приложения: тёмный скруглённый квадрат и знак SteamMark."""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing, True)

    background = QPainterPath()
    radius = size * 0.2
    background.addRoundedRect(
        QRectF(0, 0, size, size), radius, radius
    )
    gradient = QLinearGradient(0, 0, size * 0.45, size)
    gradient.setColorAt(0.0, QColor('#243b53'))
    gradient.setColorAt(1.0, QColor('#121c27'))
    painter.fillPath(background, gradient)

    painter.translate(size * 0.2, size * 0.2)
    draw_mark(
        painter,
        float(size) * 0.6,
        QColor('#dce6f0'),
        QColor(MARK_ACCENT),
    )
    painter.end()
    return pixmap


def app_icon() -> QIcon:
    """Иконка приложения из набора размеров (для окон и панели задач)."""
    global _icon_cache
    if _icon_cache is not None:
        return _icon_cache
    icon = QIcon()
    for size in (16, 24, 32, 48, 64, 128, 256):
        icon.addPixmap(icon_pixmap(size))
    _icon_cache = icon
    return icon


def chevron_pixmap(size: int = 12, color: str = '#a5b8c8') -> QPixmap:
    """Стрелка вниз для выпадающих списков (ассет для QSS)."""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing, True)
    pen = QPen(QColor(color), max(1.4, size * 0.14))
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    painter.setPen(pen)
    k = size / 12.0
    painter.drawPolyline(QPolygonF([
        QPointF(2.4 * k, 4.4 * k),
        QPointF(6.0 * k, 8.0 * k),
        QPointF(9.6 * k, 4.4 * k),
    ]))
    painter.end()
    return pixmap


def check_pixmap(size: int = 14, color: str = '#ffffff') -> QPixmap:
    """Галочка для отмеченных чекбоксов (ассет для QSS)."""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing, True)
    pen = QPen(QColor(color), max(1.8, size * 0.16))
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    painter.setPen(pen)
    k = size / 14.0
    painter.drawPolyline(QPolygonF([
        QPointF(2.6 * k, 7.3 * k),
        QPointF(5.7 * k, 10.3 * k),
        QPointF(11.4 * k, 3.8 * k),
    ]))
    painter.end()
    return pixmap
