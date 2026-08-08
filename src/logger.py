"""Модуль настройки логирования для парсеров на базе библиотеки Loguru"""

import os
import sys
from loguru import logger

# Определяем корень проекта для вычисления относительных путей
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

def format_record(record):
    """Динамически форматирует путь к файлу относительно корня проекта."""
    file_path = record["file"].path
    rel_path = os.path.relpath(file_path, PROJECT_ROOT).replace("\\", "/")
    record["extra"]["rel_path"] = f"{rel_path}:{record['line']}"
    return True

# Удаляем дефолтный обработчик
logger.remove()

# Добавляем глобальные дефолтные значения, чтобы избежать KeyError
logger.configure(extra={"component": "app", "rel_path": "unknown"})

# Обработчик для вывода в консоль
logger.add(
    sys.stdout,
    level="INFO",
    format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level: <8}</level> | <magenta>{extra[rel_path]}</magenta> | <cyan>{extra[component]}</cyan> - <level>{message}</level>",
    filter=format_record,
)

# Определяем директорию для хранения файлов логов
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)
log_file_path = os.path.join(LOG_DIR, "parser.log")

# Обработчик для записи в файл
logger.add(
    log_file_path,
    level="DEBUG",
    format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {extra[rel_path]} | {extra[component]} - {message}",
    rotation="10 MB",  # Ротация файла при достижении 10 МБ
    compression="zip", # Архив логов при ротации
    encoding="utf-8",
    filter=format_record,
)

# Экспортируем контекстный логер для парсеров
parser_log = logger.bind(component="parsers")