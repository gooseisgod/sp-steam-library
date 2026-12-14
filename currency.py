"""
Валюта отображения цен: рубли, доллары США и гривны.

Цены в базе хранятся в рублях. Для долларов и гривен применяются
курсы ЦБ РФ, которые загружаются при переключении валюты и
сохраняются в настройках Qt, чтобы приложение работало и без сети.
"""
import logging
from datetime import datetime

from PyQt5.QtCore import QSettings

import steam_api

logger = logging.getLogger(__name__)

ORGANIZATION = 'SP Steam Library'
APPLICATION = 'SP Steam Library'
CURRENCY_KEY = 'ui/currency'
RATES_KEY = 'ui/rates'
RATES_TIME_KEY = 'ui/rates_timestamp'

BASE_CURRENCY = 'RUB'
CURRENCIES = [
    ('RUB', '₽', 'Рубли'),
    ('USD', '$', 'Доллары'),
    ('UAH', '₴', 'Гривны'),
]
VALID_CURRENCIES = {code for code, _symbol, _name in CURRENCIES}
CURRENCY_NAMES = {code: name for code, _symbol, name in CURRENCIES}
CURRENCY_SYMBOLS = {code: symbol for code, symbol, _name in CURRENCIES}

# Регион Steam, в котором валюта является родной. Нужен для игр,
# заблокированных в России: цену можно показать по региону US или UA.
CURRENCY_REGIONS = {'RUB': 'ru', 'USD': 'us', 'UAH': 'ua'}
COUNTRY_NAMES = {'ru': 'Россия', 'us': 'США', 'ua': 'Украина'}

_current = BASE_CURRENCY
_rates = {BASE_CURRENCY: 1.0, 'USD': None, 'UAH': None}
_initialized = False


def _settings() -> QSettings:
    return QSettings(ORGANIZATION, APPLICATION)


def _parse_rates(text: str) -> dict:
    result = {}
    for part in (text or '').split(';'):
        if '=' not in part:
            continue
        code, value = part.split('=', 1)
        try:
            number = float(value)
        except (TypeError, ValueError):
            continue
        if number > 0:
            result[code.strip().upper()] = number
    return result


def _initialize():
    global _current, _initialized
    if _initialized:
        return

    settings = _settings()
    code = settings.value(CURRENCY_KEY, BASE_CURRENCY)
    if code not in VALID_CURRENCIES:
        code = BASE_CURRENCY

    saved = _parse_rates(settings.value(RATES_KEY, ''))
    for currency_code in ('USD', 'UAH'):
        if saved.get(currency_code):
            _rates[currency_code] = saved[currency_code]

    if code != BASE_CURRENCY and not _rates.get(code):
        code = BASE_CURRENCY
        settings.setValue(CURRENCY_KEY, code)
        settings.sync()

    _current = code
    _initialized = True


def initialize() -> str:
    """Читает сохранённую валюту и курсы. Возвращает код валюты."""
    _initialize()
    return _current


def current_currency() -> str:
    _initialize()
    return _current


def currency_name(code: str = None) -> str:
    return CURRENCY_NAMES.get(code or current_currency(), 'Рубли')


def rates_available(code: str) -> bool:
    _initialize()
    if code == BASE_CURRENCY:
        return True
    return bool(_rates.get(code))


def refresh_rates() -> bool:
    """Обновляет курсы ЦБ РФ и сохраняет их в настройках."""
    _initialize()
    data = steam_api.get_exchange_rates()
    if not data:
        return False

    changed = False
    for code in ('USD', 'UAH'):
        value = data.get(code)
        if value and value > 0:
            _rates[code] = float(value)
            changed = True
    if not changed:
        return False

    settings = _settings()
    serialized = ';'.join(
        f'{code}={_rates[code]:.6f}'
        for code in ('USD', 'UAH')
        if _rates.get(code)
    )
    settings.setValue(RATES_KEY, serialized)
    settings.setValue(
        RATES_TIME_KEY,
        datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    )
    settings.sync()
    logger.info('Курсы ЦБ сохранены: %s', serialized)
    return True


def rates_date() -> str:
    """Дата последнего успешного обновления курсов или пустая строка."""
    _initialize()
    return str(_settings().value(RATES_TIME_KEY, '') or '')


def set_current(code: str) -> bool:
    """Переключает валюту отображения и сохраняет выбор."""
    global _current
    _initialize()
    if code not in VALID_CURRENCIES:
        return False
    if code != BASE_CURRENCY and not _rates.get(code):
        return False

    _current = code
    settings = _settings()
    settings.setValue(CURRENCY_KEY, code)
    settings.sync()
    logger.info('Валюта отображения: %s', code)
    return True


def rate(code: str = None):
    """Сколько рублей за одну единицу валюты (для RUB — 1)."""
    _initialize()
    return _rates.get(code or _current)


def convert_from_rub(value, code: str = None):
    """Переводит сумму из рублей в выбранную валюту."""
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None

    code = code or _current
    if code == BASE_CURRENCY:
        return number
    exchange_rate = _rates.get(code)
    if not exchange_rate:
        return None
    return number / exchange_rate


def convert_to_rub(value, code: str) -> float:
    """
    Переводит сумму в валюте code в рубли по курсу ЦБ РФ.
    Нужно, чтобы сохранить в базу цену игры, найденной в регионе US/UA.
    Если курс неизвестен, возвращает None.
    """
    _initialize()
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None

    if code == BASE_CURRENCY:
        return number
    exchange_rate = _rates.get(code)
    if not exchange_rate:
        return None
    return round(number * exchange_rate, 2)


def region(code: str = None) -> str:
    """Регион Steam для валюты: RUB → ru, USD → us, UAH → ua."""
    return CURRENCY_REGIONS.get(code or current_currency(), 'ru')


def country_name(country: str) -> str:
    return COUNTRY_NAMES.get((country or '').lower(), (country or '').upper())


def _format_amount(amount: float, code: str) -> str:
    text = f'{amount:,.2f}'.replace(',', ' ').replace('.', ',')
    if code == 'USD':
        return f'${text}'
    if code == 'UAH':
        return f'{text} ₴'
    return f'{text} ₽'


def format_price(value, code: str = None) -> str:
    """
    Форматирует цену, хранящуюся в рублях, в выбранной валюте.
    0 отображается как «Бесплатно», None — как «—».
    """
    _initialize()
    if value is None:
        return '—'
    try:
        number = float(value)
    except (TypeError, ValueError):
        return '—'
    if number == 0:
        return 'Бесплатно'

    code = code or _current
    amount = convert_from_rub(number, code)
    if amount is None:
        # Курс ещё не загружен — не показываем неверную сумму.
        code = BASE_CURRENCY
        amount = number

    return _format_amount(amount, code)


def format_native(value, code: str) -> str:
    """
    Форматирует сумму, которая уже выражена в валюте code (без пересчёта).
    Используется для цен Steam из регионов US/UA.
    """
    if value is None:
        return '—'
    try:
        number = float(value)
    except (TypeError, ValueError):
        return '—'
    if number == 0:
        return 'Бесплатно'
    return _format_amount(number, code or BASE_CURRENCY)


def currency_label(code: str = None) -> str:
    """Подпись для списка выбора, например «Доллары ($)»."""
    code = code or current_currency()
    return f'{CURRENCY_NAMES.get(code, code)} ({CURRENCY_SYMBOLS.get(code, code)})'
