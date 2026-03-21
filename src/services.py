import math
import datetime
import json
import logging
import os

from typing import List, Dict, Any, Union

app_logger = logging.getLogger(__name__)
os.makedirs("logs", exist_ok=True)
file_handler = logging.FileHandler("logs/services.log", "w", encoding="utf-8")
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(formatter)
app_logger.addHandler(file_handler)
app_logger.setLevel(logging.DEBUG)

def investment_bank(month: str, transactions: List[Dict[str, Any]], limit: int) -> str:
    """Функция возвращает сумму, которую удалось бы отложить в 'Инвесткопилку'.

    Args:
        month (str): Месяц в формате 'YYYY-MM'.
        transactions (List[Dict[str, Any]]): Список транзакций.
        limit (int): Шаг округления.

    Returns:
        str: JSON-строка с суммой накоплений.
    """
    total_savings = 0

    for transaction in transactions:
        try:
            date_str = transaction["Дата операции"]
            if not date_str:
                continue

            date_str = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
            transaction_month = date_str.strftime("%Y-%m")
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

