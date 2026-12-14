"""
Конфигурация приложения SP Steam Library.
Все пути строятся от папки программы, а не от текущего каталога запуска.
"""
import os
import sys

if getattr(sys, 'frozen', False):
    APP_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(APP_DIR, 'steam_library.db')
LOG_PATH = os.path.join(APP_DIR, 'app.log')

APP_TITLE = 'SP Steam Library'
APP_SUBTITLE = 'Поиск игр Steam и личная библиотека'

WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
MIN_WINDOW_WIDTH = 1024
MIN_WINDOW_HEIGHT = 700

# Регион и язык запросов к Steam Store API
STEAM_CC = 'ru'
STEAM_LANG = 'russian'

# Таймаут сетевых запросов, секунд
REQUEST_TIMEOUT = 10

# Steam Store API
STEAM_SEARCH_URL = 'https://store.steampowered.com/api/storesearch/'
STEAM_DETAILS_URL = 'https://store.steampowered.com/api/appdetails'

# CheapShark API — источник исторического минимума цены
CHEAPSHARK_URL = 'https://www.cheapshark.com/api/1.0/games'

# Курс ЦБ РФ (USD -> RUB), используется для перевода исторического минимума
CBR_DAILY_URL = 'https://www.cbr-xml-daily.ru/daily_json.js'
