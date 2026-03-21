from __future__ import annotations

import datetime
import json
import logging
import math
import os
from collections import defaultdict
from typing import Any

app_logger = logging.getLogger(__name__)
os.makedirs("logs", exist_ok=True)
file_handler = logging.FileHandler("logs/services.log", "w", encoding="utf-8")
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(formatter)
app_logger.addHandler(file_handler)
app_logger.setLevel(logging.DEBUG)


def investment_bank(month: str, transactions: list[dict[str, Any]], limit: int) -> str:
    """Рассчитывает сумму накоплений в "Инвесткопилке" за месяц.

    Функция округляет суммы трат вверх до указанного лимита и считает разницу.

    Args:
        month (str): Месяц для расчета в формате 'YYYY-MM'.
        transactions (list[dict[str, Any]]): Список словарей с транзакциями.
        limit (int): Шаг округления (например, 10, 50, 100).

    Returns:
        str: JSON-строка с ключом 'investment_bank' и суммой накоплений.
    """
    if limit <= 0:
        app_logger.error(f"Некорректный лимит округления: {limit}")
        return json.dumps({"investment_bank": 0.0})

    total_savings = 0

    for transaction in transactions:
        try:
            date_str = transaction["Дата операции"]
            if not date_str:
                continue

            date_obj = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
            transaction_month = date_obj.strftime("%Y-%m")
            if month != transaction_month:
                continue

            amount = transaction.get("Сумма операции")

            if amount is None:
                continue

            if amount >= 0:
                continue

            abs_amount = abs(amount)
            rounded_sum = math.ceil(abs_amount / limit) * limit
            total_savings += rounded_sum - abs_amount

        except (ValueError, TypeError, KeyError) as e:
            app_logger.error(f"Ошибка при обработке транзакции {transaction}: {e}")
            continue

    return json.dumps({"investment_bank": round(total_savings, 2)})


def cashback_categories(year: int, month: int, transactions: list[dict[str, Any]]) -> str:
    """Анализирует категории для повышенного кешбэка за указанный месяц.

    Функция фильтрует транзакции по году и месяцу, суммирует кешбэк по категориям.

    Args:
        year (int): Год анализа.
        month (int): Месяц анализа (1-12).
        transactions (list[dict[str, Any]]): Список словарей с транзакциями.

    Returns:
        str: JSON-строка со словарем категорий и суммой кешбэка.
    """

    def is_match(t: dict[str, Any]) -> bool:
        try:
            date_str = t.get("Дата операции")
            if not date_str:
                return False
            dt = datetime.datetime.strptime(date_str, "%Y-%m-%d")
            return dt.year == year and dt.month == month
        except Exception:
            return False

    filtered_transactions = filter(is_match, transactions)

    result_dict: defaultdict[str, float] = defaultdict(float)

    for t in filtered_transactions:
        category = t.get("Категория")
        cashback = t.get("Кэшбэк")

        if category and cashback is not None:
            try:
                result_dict[category] += float(cashback)
            except (ValueError, TypeError) as e:
                app_logger.error(f"Неверная категория данных {category}: {e}")
                continue

    return json.dumps(result_dict, ensure_ascii=False, indent=4)
