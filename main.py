"""
Точка входа SP Steam Library.

Порядок запуска:
1. настройка логирования;
2. проверка/создание локальной БД (с восстановлением при повреждении);
3. экран входа;
4. главное окно.
"""
import logging
import os
import sys


def _short_path(path: str) -> str:
    """
    Windows: короткий путь 8.3 (латиница).

    Qt не загружает платформенный плагин, если путь к PyQt5 содержит
    кириллицу (например, «практика»). Короткий путь всегда латинский.
    """
    if os.name != 'nt' or all(ord(ch) < 128 for ch in path):
        return path
    try:
        import ctypes
        buffer = ctypes.create_unicode_buffer(32768)
        length = ctypes.windll.kernel32.GetShortPathNameW(path, buffer, 32768)
        if length:
            return buffer.value
    except Exception:
        pass
    return path


def configure_qt_plugin_paths():
    """Задаёт короткие пути к плагинам Qt до создания QApplication."""
    try:
        import PyQt5
        plugins = os.path.join(
            os.path.dirname(os.path.abspath(PyQt5.__file__)),
            'Qt5', 'plugins',
        )
        short_plugins = _short_path(plugins)
        if short_plugins != plugins:
            os.environ['QT_PLUGIN_PATH'] = short_plugins
            os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = os.path.join(
                short_plugins, 'platforms'
            )
    except Exception:
        pass


configure_qt_plugin_paths()

from PyQt5.QtWidgets import QApplication, QMessageBox  # noqa: E402

import config  # noqa: E402
import db  # noqa: E402
import init_db  # noqa: E402
import theme  # noqa: E402


def setup_logging():
    logging.basicConfig(
        filename=config.LOG_PATH,
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
        encoding='utf-8',
    )
    logging.getLogger(__name__).info('Запуск приложения')


def install_excepthook():
    def _hook(exc_type, exc_value, exc_tb):
        logging.getLogger('uncaught').critical(
            'Необработанное исключение',
            exc_info=(exc_type, exc_value, exc_tb),
        )
        sys.__excepthook__(exc_type, exc_value, exc_tb)

    sys.excepthook = _hook


def prepare_database(parent=None) -> bool:
    """
    Создаёт БД при первом запуске. При повреждении предлагает
    пересоздать базу (старый файл сохраняется рядом).
    """
    if not os.path.exists(config.DB_PATH):
        try:
            init_db.create_database()
            db.ensure_default_admin()
            return True
        except Exception as exc:
            logging.exception('Не удалось создать базу данных')
            QMessageBox.critical(
                parent, 'Ошибка базы данных',
                f'Не удалось создать базу данных:\n{exc}'
            )
            return False

    ok, error = db.check_database()
    if ok:
        try:
            db.ensure_default_admin()
            return True
        except Exception as exc:
            logging.exception('Ошибка при проверке пользователей')
            QMessageBox.critical(
                parent, 'Ошибка базы данных',
                f'Не удалось подготовить базу данных:\n{exc}'
            )
            return False

    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Critical)
    box.setWindowTitle('Повреждение базы данных')
    box.setText(
        'База данных повреждена или имеет неверную структуру.\n\n'
        f'Техническая информация: {error}'
    )
    box.setInformativeText(
        'Можно пересоздать базу. Старый файл будет сохранён рядом '
        'с приложением с пометкой «corrupt».'
    )
    recreate_btn = box.addButton('Пересоздать базу', QMessageBox.AcceptRole)
    box.addButton('Выход', QMessageBox.RejectRole)
    box.exec_()

    if box.clickedButton() is not recreate_btn:
        return False

    try:
        moved = db.move_corrupt_database()
        init_db.create_database()
        db.ensure_default_admin()
    except Exception as exc:
        logging.exception('Не удалось пересоздать базу данных')
        QMessageBox.critical(
            parent, 'Ошибка восстановления',
            f'Не удалось пересоздать базу данных:\n{exc}'
        )
        return False

    QMessageBox.information(
        parent, 'База восстановлена',
        'Создана новая база данных.\n\n'
        f'Старый файл сохранён как:\n{moved}'
    )
    return True


def main():
    setup_logging()
    install_excepthook()

    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    theme.apply_theme(app)
    app.setApplicationName(config.APP_TITLE)

    from gui.steam_mark import app_icon
    app.setWindowIcon(app_icon())

    if not prepare_database():
        sys.exit(1)

    from gui.auth_dialog import AuthDialog
    auth = AuthDialog()
    if auth.exec_() != AuthDialog.Accepted or not auth.user:
        sys.exit(0)

    from gui.main_window import MainWindow
    window = MainWindow(auth.user)
    window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
