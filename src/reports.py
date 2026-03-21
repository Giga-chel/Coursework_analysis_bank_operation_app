from __future__ import annotations

import datetime
import functools
import json
import logging
import math
import os
from typing import Any, Callable

import pandas as pd

app_logger = logging.getLogger(__name__)
os.makedirs("logs", exist_ok=True)
file_handler = logging.FileHandler("logs/reports.log", "w", encoding="utf-8")
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(formatter)
app_logger.addHandler(file_handler)
app_logger.setLevel(logging.DEBUG)


def report_to_file(filename: str | None = None) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Декоратор для записи результата работы функции в JSON-файл.

    Записывает результат, возвращаемый функцией, в файл.
    Если имя файла не указано, создает файл с именем функции.

    Args:
        filename (str, optional): Имя файла для записи. По умолчанию None.

    Returns:
        Callable: Декоратор, оборачивающий функцию.
    """

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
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


@report_to_file
def spending_by_weekday(df: pd.DataFrame, date: str | None = None, category: str | None = None) -> str:
    """Возвращает средние траты в рабочие и выходные дни за последние 3 месяца.

    Анализирует траты за период от указанной даты назад на 3 месяца.
    Разделяет операции на рабочие дни (Пн-Пт) и выходные (Сб-Вс).

    Args:
        df (pd.DataFrame): DataFrame с транзакциями.
        date (str, optional): Дата отсчета в формате 'YYYY-MM-DD'.
                              Если не указана, используется текущая дата. По умолчанию None.
        category (str, optional): Категория для фильтрации транзакций.
                                  Если не указана, учитываются все категории. По умолчанию None.

    Returns:
        str: JSON-строка со средними тратами для рабочих и выходных дней.
             Формат: {"Рабочие дни": 100.0, "Выходные дни": 200.0}.
    """
    df["Дата операции"] = pd.to_datetime(df["Дата операции"], errors="coerce", dayfirst=True)
    if date is None:
        current_date = datetime.datetime.now()
    else:
        current_date = datetime.datetime.strptime(date, "%Y-%m-%d")

    start_date = current_date - pd.DateOffset(months=3)

    mask = (df["Дата операции"] >= start_date) & (df["Дата операции"] <= current_date)
    filtered_df = df[mask]

    if category is not None:
        filtered_df = filtered_df[filtered_df["Категория"] == category]

    expenses_only = filtered_df[filtered_df["Сумма операции"] < 0]
    mask_work = expenses_only["Дата операции"].dt.dayofweek < 5
    avg_work_expenses = abs(expenses_only[mask_work]["Сумма операции"].mean())
    mask_weekend = expenses_only["Дата операции"].dt.dayofweek >= 5
    avg_weekend_expenses = abs(expenses_only[mask_weekend]["Сумма операции"].mean())

    if math.isnan(avg_work_expenses):
        avg_work_expenses = 0
    if math.isnan(avg_weekend_expenses):
        avg_weekend_expenses = 0

    result_dict = {
        "Рабочие дни": round(avg_work_expenses, 2),
        "Выходные дни": round(avg_weekend_expenses, 2),
    }

    return json.dumps(result_dict, ensure_ascii=False)
