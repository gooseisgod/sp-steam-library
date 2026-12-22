"""
Выгрузка статистики в книгу Excel (.xlsx).

Модуль не зависит от Qt: на вход получает словарь статистики из
db.get_stats(), область (personal/global) и данные пользователя.
Цены из базы (рубли) пересчитываются в валюту отображения по курсу ЦБ РФ.
Если выбрана не рублёвая валюта, рядом с ценой в валюте выводится цена
в рублях; если выбраны рубли, остаётся только рублёвый столбец.
"""
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

import currency

SCOPE_TITLES = {
    'personal': 'Моя библиотека',
    'global': 'Вся база',
}

TITLE_FILL = PatternFill('solid', fgColor='1B2838')
HEADER_FILL = PatternFill('solid', fgColor='2A475E')
TOTAL_FILL = PatternFill('solid', fgColor='D9E2F3')
LABEL_FILL = PatternFill('solid', fgColor='EEF3F7')

THIN = Side(style='thin', color='B7C9D6')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

TITLE_FONT = Font(name='Calibri', size=14, bold=True, color='FFFFFF')
HEADER_FONT = Font(name='Calibri', size=11, bold=True, color='FFFFFF')
BOLD_FONT = Font(name='Calibri', size=11, bold=True, color='14212B')
BASE_FONT = Font(name='Calibri', size=11, color='14212B')
NOTE_FONT = Font(name='Calibri', size=10, italic=True, color='5D6B78')

LEFT = Alignment(horizontal='left', vertical='center')
CENTER = Alignment(horizontal='center', vertical='center')
RIGHT = Alignment(horizontal='right', vertical='center')
WRAP_LEFT = Alignment(horizontal='left', vertical='top', wrap_text=True)


def _effective_currency(code: str) -> str:
    """Валюта для записи в книгу: без курса ЦБ показываем рубли, как в окне."""
    if code == currency.BASE_CURRENCY or currency.rate(code):
        return code
    return currency.BASE_CURRENCY


def _rub_number(value_rub):
    """Сумма в рублях, округлённая до копеек."""
    if value_rub is None:
        return None
    return round(float(value_rub), 2)


def _money_number(value_rub, code: str):
    """Переводит рубли в валюту отображения и округляет до копеек."""
    if value_rub is None:
        return None
    amount = currency.convert_from_rub(value_rub, code)
    if amount is None:
        amount = float(value_rub)
    return round(float(amount), 2)


def _price_format(symbol: str) -> str:
    """Числовой формат цены: символ валюты, для нуля — «Бесплатно»."""
    quoted = (symbol or '').replace('"', '""')
    return (
        f'#,##0.00\\ "{quoted}";'
        f'-#,##0.00\\ "{quoted}";'
        f'"Бесплатно"'
    )


def _style_title(ws, last_column: str, text: str):
    ws.merge_cells(f'A1:{last_column}1')
    cell = ws['A1']
    cell.value = text
    cell.font = TITLE_FONT
    cell.fill = TITLE_FILL
    cell.alignment = LEFT
    ws.row_dimensions[1].height = 26


def _style_header_row(ws, row: int, columns: int,
                      left_columns: tuple = (1,)):
    for col in range(1, columns + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = LEFT if col in left_columns else CENTER
        cell.border = BORDER
    ws.row_dimensions[row].height = 22


def _style_note(ws, row: int, last_column: str, text: str, height: int):
    ws.merge_cells(f'A{row}:{last_column}{row}')
    cell = ws.cell(row=row, column=1, value=text)
    cell.font = NOTE_FONT
    cell.alignment = WRAP_LEFT
    ws.row_dimensions[row].height = height


def _set_price_cell(ws, row: int, column: int, value, number_format: str):
    """Ячейка цены: число с форматом валюты или «—», если цены нет."""
    cell = ws.cell(row=row, column=column)
    cell.font = BASE_FONT
    cell.border = BORDER
    cell.alignment = RIGHT
    if value is None:
        cell.value = '—'
    else:
        cell.value = value
        cell.number_format = number_format
    return cell


def _write_games_section(ws, start_row: int, games: list, code: str,
                         has_rub_column: bool, last_column: str):
    """Список игр области статистики под таблицей показателей."""
    symbol = currency.CURRENCY_SYMBOLS.get(code, code)
    rub_symbol = currency.CURRENCY_SYMBOLS.get(currency.BASE_CURRENCY, '₽')
    price_format = _price_format(symbol)
    rub_format = _price_format(rub_symbol)

    section_row = start_row
    ws.merge_cells(f'A{section_row}:{last_column}{section_row}')
    title = ws.cell(
        row=section_row, column=1,
        value=f'Игры, учтённые в статистике ({len(games)})',
    )
    title.font = HEADER_FONT
    title.fill = HEADER_FILL
    title.alignment = LEFT
    ws.row_dimensions[section_row].height = 22

    headers = ['Название', 'Издатель', 'Основной жанр', f'Цена, {symbol}']
    if has_rub_column:
        headers.append('Цена, ₽')
    header_row = section_row + 1
    for col, text in enumerate(headers, start=1):
        ws.cell(row=header_row, column=col, value=text)
    _style_header_row(ws, header_row, len(headers), left_columns=(1, 2, 3))

    row = header_row + 1
    if not games:
        ws.merge_cells(f'A{row}:{last_column}{row}')
        cell = ws.cell(
            row=row, column=1,
            value='В выбранной области статистики нет игр.',
        )
        cell.font = BASE_FONT
        cell.alignment = LEFT
        ws.row_dimensions[row].height = 20
        row += 1
    else:
        for game in games:
            text_values = [
                game.get('title') or '—',
                game.get('publisher') or '—',
                game.get('main_genre') or '—',
            ]
            for col, value in enumerate(text_values, start=1):
                cell = ws.cell(row=row, column=col, value=value)
                cell.font = BASE_FONT
                cell.border = BORDER
                cell.alignment = LEFT

            raw_price = game.get('current_price')
            if has_rub_column:
                _set_price_cell(
                    ws, row, 4, _money_number(raw_price, code), price_format
                )
                _set_price_cell(
                    ws, row, 5, _rub_number(raw_price), rub_format
                )
            else:
                _set_price_cell(
                    ws, row, 4, _rub_number(raw_price), rub_format
                )
            row += 1

    _style_note(
        ws, row + 1, last_column,
        'В список включены все игры выбранной области статистики. '
        'Для игр без указанной цены стоит «—», бесплатные игры '
        'отображаются как «Бесплатно».',
        26,
    )


def _write_summary_sheet(wb, stats: dict, scope: str, user: dict,
                         code: str, exported_at: datetime):
    ws = wb.active
    ws.title = 'Статистика'
    symbol = currency.CURRENCY_SYMBOLS.get(code, code)
    has_rub_column = code != currency.BASE_CURRENCY
    last_column = 'E' if has_rub_column else 'D'
    currency_text = (
        f'{currency.CURRENCY_NAMES.get(code, code)} ({symbol}), {code}'
    )
    scope_title = SCOPE_TITLES.get(scope, SCOPE_TITLES['personal'])
    price_format = _price_format(symbol)
    rub_format = _price_format(
        currency.CURRENCY_SYMBOLS.get(currency.BASE_CURRENCY, '₽')
    )

    _style_title(ws, last_column, 'SP Steam Library — статистика')

    info_rows = [
        ('Дата формирования', exported_at),
        ('Пользователь',
         f'{user.get("username", "—")} ({user.get("role", "—")})'),
        ('Область статистики', scope_title),
        ('Валюта', currency_text),
    ]
    row = 3
    for label, value in info_rows:
        ws.cell(row=row, column=1, value=label).font = BOLD_FONT
        ws.cell(row=row, column=1).fill = LABEL_FILL
        ws.cell(row=row, column=1).border = BORDER
        ws.cell(row=row, column=1).alignment = LEFT
        cell = ws.cell(row=row, column=2, value=value)
        cell.font = BASE_FONT
        cell.border = BORDER
        cell.alignment = LEFT
        if label == 'Дата формирования':
            cell.number_format = 'dd.mm.yyyy hh:mm'
        row += 1

    header_row = 8
    headers = ['Показатель', f'Значение, {symbol}']
    if has_rub_column:
        headers.append('В рублях, ₽')
    for col, text in enumerate(headers, start=1):
        ws.cell(row=header_row, column=col, value=text)
    _style_header_row(ws, header_row, len(headers))

    indicators = [
        ('Всего игр', int(stats.get('count') or 0), False),
        ('Игр с указанной ценой',
         int(stats.get('count_with_price') or 0), False),
        ('Средняя цена', stats.get('avg_price'), True),
        ('Минимальная цена', stats.get('min_price'), True),
        ('Максимальная цена', stats.get('max_price'), True),
    ]
    row = header_row + 1
    for label, raw_value, is_money in indicators:
        label_cell = ws.cell(row=row, column=1, value=label)
        label_cell.font = BASE_FONT
        label_cell.fill = LABEL_FILL
        label_cell.border = BORDER
        label_cell.alignment = LEFT

        if is_money:
            _set_price_cell(
                ws, row, 2, _money_number(raw_value, code), price_format
            )
            if has_rub_column:
                _set_price_cell(
                    ws, row, 3, _rub_number(raw_value), rub_format
                )
        else:
            value_cell = ws.cell(row=row, column=2, value=int(raw_value or 0))
            value_cell.font = BASE_FONT
            value_cell.border = BORDER
            value_cell.alignment = RIGHT
            value_cell.number_format = '0'
            if has_rub_column:
                dash = ws.cell(row=row, column=3, value='—')
                dash.font = BASE_FONT
                dash.border = BORDER
                dash.alignment = RIGHT
        row += 1

    note = (
        'Средняя, минимальная и максимальная цены рассчитаны по играм, '
        'у которых указана текущая цена.'
    )
    if has_rub_column:
        note += ' Цены показаны в выбранной валюте и дополнительно в рублях.'
        rate = currency.rate(code)
        if rate:
            note += f' Курс ЦБ РФ: 1 {code} = {rate:.4f} ₽.'
    note_row = row + 1
    _style_note(ws, note_row, last_column, note, 34)

    _write_games_section(
        ws, note_row + 2, list(stats.get('games') or []),
        code, has_rub_column, last_column,
    )

    ws.column_dimensions['A'].width = 38
    ws.column_dimensions['B'].width = 26
    ws.column_dimensions['C'].width = 22
    ws.column_dimensions['D'].width = 16
    ws.column_dimensions['E'].width = 16


def _write_genres_sheet(wb, stats: dict, code: str):
    ws = wb.create_sheet('По жанрам')
    symbol = currency.CURRENCY_SYMBOLS.get(code, code)
    price_format = _price_format(symbol)
    rows = list(stats.get('by_genre') or [])
    total = sum(int(item.get('count') or 0) for item in rows)

    _style_title(ws, 'D', 'SP Steam Library — распределение игр по жанрам')
    ws.cell(row=3, column=1, value='Жанр')
    ws.cell(row=3, column=2, value='Количество игр')
    ws.cell(row=3, column=3, value=f'Средняя цена, {symbol}')
    ws.cell(row=3, column=4, value='Доля, %')
    _style_header_row(ws, 3, 4)

    row = 4
    for item in rows:
        count = int(item.get('count') or 0)
        share = round(count * 100.0 / total, 1) if total else 0.0
        name_cell = ws.cell(row=row, column=1, value=item.get('name') or '—')
        name_cell.font = BASE_FONT
        name_cell.border = BORDER
        name_cell.alignment = LEFT

        count_cell = ws.cell(row=row, column=2, value=count)
        count_cell.font = BASE_FONT
        count_cell.border = BORDER
        count_cell.alignment = RIGHT
        count_cell.number_format = '0'

        avg_price = item.get('avg_price')
        _set_price_cell(
            ws, row, 3, _money_number(avg_price, code), price_format
        )

        share_cell = ws.cell(row=row, column=4, value=share)
        share_cell.font = BASE_FONT
        share_cell.border = BORDER
        share_cell.alignment = RIGHT
        share_cell.number_format = '0.0'
        row += 1

    if rows:
        total_values = ['Итого', total, None, 100.0]
        for col, value in enumerate(total_values, start=1):
            cell = ws.cell(row=row, column=col, value=value)
            cell.font = BOLD_FONT
            cell.fill = TOTAL_FILL
            cell.border = BORDER
            cell.alignment = RIGHT if col > 1 else LEFT
            if col == 2:
                cell.number_format = '0'
            elif col == 3:
                cell.value = None
                cell.number_format = price_format
            elif col == 4:
                cell.number_format = '0.0'
        row += 1
    else:
        ws.merge_cells(start_row=row, start_column=1,
                       end_row=row, end_column=4)
        cell = ws.cell(row=row, column=1,
                       value='Нет игр для расчёта распределения по жанрам.')
        cell.font = BASE_FONT
        cell.alignment = LEFT
        row += 1

    _style_note(
        ws, row + 1, 'D',
        'Доля рассчитана от суммарного количества записей по жанрам; '
        'одна игра может учитываться в нескольких жанрах.',
        30,
    )

    ws.column_dimensions['A'].width = 36
    ws.column_dimensions['B'].width = 18
    ws.column_dimensions['C'].width = 20
    ws.column_dimensions['D'].width = 14
    ws.freeze_panes = 'A4'


def export_stats_xlsx(path: str, stats: dict, scope: str, user: dict,
                      exported_at: datetime = None) -> str:
    """
    Сохраняет статистику в книгу Excel по пути path.

    Лист «Статистика» содержит дату формирования, область, пользователя,
    валюту и сводные показатели (при не рублёвой валюте — ещё и суммы
    в рублях), а ниже — список игр области: название, издатель, основной
    жанр, цена в валюте и в рублях. Лист «По жанрам» — распределение игр
    по жанрам. Возвращает путь к сохранённому файлу.
    """
    exported_at = exported_at or datetime.now()
    code = _effective_currency(currency.current_currency())

    wb = Workbook()
    _write_summary_sheet(wb, stats or {}, scope, user or {}, code, exported_at)
    _write_genres_sheet(wb, stats or {}, code)
    wb.save(path)
    return path
