"""
Интеграция с открытыми API:

* Steam Store Search API — поиск игр;
* Steam Store appdetails API — карточка игры;
* CheapShark API — исторический минимум цены;
* ЦБ РФ (cbr-xml-daily.ru) — курс USD/RUB для перевода минимума.

Все сетевые ошибки приводятся к ApiError с понятным пользователю текстом.
"""
import html
import logging
import re
import time
from datetime import datetime

import requests

import config

logger = logging.getLogger(__name__)

HEADERS = {
    'User-Agent': 'SPSteamLibrary/1.0 (student practice project)',
    'Accept': 'application/json',
}

MONTHS_RU = {
    'янв': 1, 'фев': 2, 'мар': 3, 'апр': 4, 'май': 5, 'мая': 5,
    'июн': 6, 'июл': 7, 'авг': 8, 'сен': 9, 'окт': 10, 'ноя': 11,
    'дек': 12,
}
MONTHS_EN = {
    'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
    'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12,
}

_rate_cache = {'rates': None, 'timestamp': 0.0}
_RATE_TTL = 60 * 60  # курсы кэшируются на час


class ApiError(Exception):
    """Ошибка обращения к внешнему API."""


class RegionBlockedError(ApiError):
    """Игра недоступна (заблокирована) в выбранном регионе."""


def _get_json(url: str, params: dict = None) -> dict:
    """GET-запрос с обработкой сетевых и HTTP-ошибок."""
    try:
        response = requests.get(
            url,
            params=params,
            headers=HEADERS,
            timeout=config.REQUEST_TIMEOUT,
        )
    except requests.exceptions.Timeout:
        raise ApiError(
            'Сервер не ответил за отведённое время.\n'
            'Проверьте подключение к интернету и попробуйте ещё раз.'
        )
    except requests.exceptions.ConnectionError:
        raise ApiError(
            'Нет подключения к интернету или сервер недоступен.\n'
            'Проверьте сеть и повторите запрос.'
        )
    except requests.exceptions.RequestException as exc:
        raise ApiError(f'Ошибка сети: {exc}')

    if response.status_code >= 400:
        raise ApiError(
            f'Сервер вернул ошибку HTTP {response.status_code}.\n'
            'Попробуйте позже или проверьте запрос.'
        )

    try:
        return response.json()
    except ValueError:
        raise ApiError(
            'Сервер вернул некорректный ответ (не JSON).\n'
            'Возможно, API временно недоступен.'
        )


def _kopecks_to_rub(value):
    """Steam отдаёт цены в копейках; переводим в рубли."""
    if value is None:
        return None
    try:
        return round(float(value) / 100.0, 2)
    except (TypeError, ValueError):
        return None


def _clean_text(value: str) -> str:
    if not value:
        return ''
    text = re.sub(r'<[^>]+>', ' ', value)
    text = html.unescape(text)
    return re.sub(r'\s+', ' ', text).strip()


def parse_release_date(text: str):
    """
    Разбирает дату выхода Steam.
    Возвращает (ISO-дата или None, исходный текст).
    Примеры: «10 окт. 2007 г.», «12 December, 2024», «2024».
    """
    raw = (text or '').strip()
    if not raw:
        return None, ''

    # Русский формат: 10 окт. 2007 г.
    match = re.search(r'(\d{1,2})\s+([А-Яа-яЁё]+)\.?\s+(\d{4})', raw)
    if match:
        day = int(match.group(1))
        month = MONTHS_RU.get(match.group(2).lower()[:3])
        year = int(match.group(3))
        if month and 1 <= day <= 31:
            return f'{year:04d}-{month:02d}-{day:02d}', raw

    # Английский формат: 12 December, 2024 / December 12, 2024
    match = re.search(r'(\d{1,2})\s+([A-Za-z]+),?\s+(\d{4})', raw)
    if match:
        day = int(match.group(1))
        month = MONTHS_EN.get(match.group(2).lower()[:3])
        year = int(match.group(3))
        if month and 1 <= day <= 31:
            return f'{year:04d}-{month:02d}-{day:02d}', raw

    match = re.search(r'([A-Za-z]+)\s+(\d{1,2}),?\s+(\d{4})', raw)
    if match:
        month = MONTHS_EN.get(match.group(1).lower()[:3])
        day = int(match.group(2))
        year = int(match.group(3))
        if month and 1 <= day <= 31:
            return f'{year:04d}-{month:02d}-{day:02d}', raw

    # Числовой формат: 12.12.2024
    match = re.search(r'(\d{1,2})\.(\d{1,2})\.(\d{4})', raw)
    if match:
        day, month, year = map(int, match.groups())
        if 1 <= day <= 31 and 1 <= month <= 12:
            return f'{year:04d}-{month:02d}-{day:02d}', raw

    return None, raw


def search_games(query: str, country: str = None) -> list:
    """
    Ищет игры в Steam Store.
    Возвращает список словарей: appid, title, price_final, price_initial,
    discount_percent, currency, tiny_image.

    country — код региона Steam. По умолчанию регион из config.STEAM_CC.
    Регион US/UA нужен, чтобы получить цены игр, заблокированных в ru.
    """
    query = (query or '').strip()
    if not query:
        return []

    data = _get_json(
        config.STEAM_SEARCH_URL,
        {
            'term': query,
            'l': config.STEAM_LANG,
            'cc': (country or config.STEAM_CC or 'ru').lower(),
        },
    )

    items = data.get('items') or []
    result = []
    for item in items:
        if item.get('type') not in (None, 'app'):
            continue
        try:
            appid = int(item.get('id'))
        except (TypeError, ValueError):
            continue

        price = item.get('price') or {}
        final = _kopecks_to_rub(price.get('final'))
        initial = _kopecks_to_rub(price.get('initial'))
        discount = 0
        if initial and final and initial > 0 and final < initial:
            discount = round((1 - final / initial) * 100)

        result.append({
            'appid': appid,
            'title': item.get('name') or f'App {appid}',
            'price_final': final,
            'price_initial': initial,
            'discount_percent': discount,
            'currency': price.get('currency') or 'RUB',
            'tiny_image': item.get('tiny_image') or '',
        })

    return result


def get_exchange_rates(force: bool = False):
    """
    Возвращает курсы ЦБ РФ: сколько рублей за 1 доллар и за 1 гривну.
    Например: {'USD': 82.7937, 'UAH': 1.82952}.
    При ошибке сети возвращает None.
    """
    now = time.time()
    cached = _rate_cache['rates']
    if (
        not force
        and cached
        and now - _rate_cache['timestamp'] < _RATE_TTL
    ):
        return dict(cached)

    try:
        data = _get_json(config.CBR_DAILY_URL)
        valute = data.get('Valute') or {}
        rates = {}
        for code in ('USD', 'UAH'):
            item = valute.get(code) or {}
            nominal = float(item.get('Nominal') or 1)
            value = float(item.get('Value') or 0)
            if nominal > 0 and value > 0:
                rates[code] = round(value / nominal, 6)
        if not rates:
            return None
        _rate_cache['rates'] = rates
        _rate_cache['timestamp'] = now
        return dict(rates)
    except (ApiError, TypeError, ValueError) as exc:
        logger.warning('Не удалось получить курсы ЦБ: %s', exc)
        return None


def get_usd_rub_rate():
    """Возвращает курс ЦБ РФ: сколько рублей за 1 доллар, или None."""
    rates = get_exchange_rates()
    return rates.get('USD') if rates else None


def get_historical_low(appid: int):
    """
    Возвращает исторический минимум цены по данным CheapShark:
    {'usd': float, 'rub': float|None, 'date': 'дд.мм.гггг'|None}
    или None, если данных нет.
    """
    try:
        games = _get_json(config.CHEAPSHARK_URL, {'steamAppID': appid})
        if not isinstance(games, list) or not games:
            return None

        game = None
        for item in games:
            if str(item.get('steamAppID')) == str(appid):
                game = item
                break
        if game is None:
            game = games[0]

        game_id = game.get('gameID')
        if not game_id:
            return None

        info = _get_json(config.CHEAPSHARK_URL, {'id': game_id})
        cheapest = (info or {}).get('cheapestPriceEver') or {}
        usd = float(cheapest.get('price'))
        if usd < 0:
            return None

        date_text = None
        timestamp = cheapest.get('date')
        if timestamp:
            try:
                date_text = datetime.fromtimestamp(
                    int(timestamp)
                ).strftime('%d.%m.%Y')
            except (ValueError, OSError, OverflowError):
                date_text = None

        rate = get_usd_rub_rate()
        return {
            'usd': round(usd, 2),
            'rub': round(usd * rate, 2) if rate else None,
            'date': date_text,
        }
    except (ApiError, TypeError, ValueError, KeyError) as exc:
        logger.warning('Исторический минимум для appid=%s недоступен: %s', appid, exc)
        return None


def get_game_details(appid: int, country: str = None) -> dict:
    """
    Возвращает подробную информацию об игре из Steam Store API.
    Исторический минимум подтягивается отдельно из CheapShark.

    country — код региона Steam (ru, us, ua). По умолчанию регион из
    config.STEAM_CC. Для игр, заблокированных в России, карточку можно
    запросить в регионе выбранной валюты (us для USD, ua для UAH).
    """
    country = (country or config.STEAM_CC or 'ru').lower()
    data = _get_json(
        config.STEAM_DETAILS_URL,
        {
            'appids': appid,
            'l': config.STEAM_LANG,
            'cc': country,
        },
    )

    entry = (data or {}).get(str(appid)) or {}
    if not entry.get('success') or not entry.get('data'):
        raise RegionBlockedError(
            f'Игра заблокирована или недоступна в регионе {country}.\n'
            'Steam не предоставляет для неё цену и описание.'
        )

    d = entry['data']
    price = d.get('price_overview') or {}
    current_price = _kopecks_to_rub(price.get('final'))
    if d.get('is_free'):
        current_price = 0.0

    release = d.get('release_date') or {}
    release_iso, release_raw = parse_release_date(release.get('date'))

    genres = [
        g.get('description') for g in (d.get('genres') or [])
        if g.get('description')
    ][:3]

    historical = get_historical_low(appid)
    low_rub = historical['rub'] if historical else None
    low_usd = historical['usd'] if historical else None

    if historical and low_rub is not None:
        low_note = '≈ переведено с USD по курсу ЦБ РФ'
    elif historical and low_usd is not None:
        low_note = 'Курс ЦБ РФ недоступен, показана цена в USD'
    else:
        low_note = 'Данных об историческом минимуме нет'

    return {
        'appid': int(appid),
        'title': d.get('name') or f'App {appid}',
        'developers': d.get('developers') or [],
        'publishers': d.get('publishers') or [],
        'release_date': release_iso,
        'release_date_raw': release_raw,
        'current_price': current_price,
        'currency': price.get('currency') or 'RUB',
        'price_formatted': price.get('final_formatted') or '',
        'price_native': current_price,
        'price_country': country,
        'discount_percent': int(price.get('discount_percent') or 0),
        'genres': genres,
        'header_image': d.get('header_image') or '',
        'short_description': _clean_text(d.get('short_description') or ''),
        'historical_low': low_rub,
        'historical_low_usd': low_usd,
        'historical_low_date': historical['date'] if historical else None,
        'historical_low_note': low_note,
        'is_free': bool(d.get('is_free')),
    }
