import math
import datetime
import json
import logging
import os
import functools
import pandas as pd

app_logger = logging.getLogger(__name__)
os.makedirs("logs", exist_ok=True)
file_handler = logging.FileHandler("logs/reports.log", "w", encoding="utf-8")
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(formatter)
app_logger.addHandler(file_handler)
app_logger.setLevel(logging.DEBUG)


def report_to_file(filename=None):
    """Декоратор для записи результата работы функции в JSON-файл.

    Записывает результат, возвращаемый функцией, в файл.
    Если имя файла не указано, создает файл с именем функции.

    Args:
        filename (str, optional): Имя файла для записи. По умолчанию None.

    Returns:
        Callable: Декоратор, оборачивающий функцию.
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)

            if isinstance(filename, str):
                final_name = filename
            else:
                final_name = f"{func.__name__}.json"

            if isinstance(result, dict):
                data_to_write = json.dumps(result)
            else:
                data_to_write = result

            with open(final_name, "w", encoding="utf-8") as f:
                f.write(data_to_write)

            return result

        return wrapper

    if callable(filename):
        return decorator(filename)
    else:
        return decorator

