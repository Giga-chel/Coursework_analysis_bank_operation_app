from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timedelta
from typing import Any

import pandas as pd

from src.utils import get_currency_rates, get_stock_prices, load_user_settings

app_logger = logging.getLogger(__name__)
os.makedirs("logs", exist_ok=True)
file_handler = logging.FileHandler("logs/views.log", "w", encoding="utf-8")
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(formatter)
app_logger.addHandler(file_handler)
app_logger.setLevel(logging.DEBUG)


def events(df: pd.DataFrame, date: str, range_type: str = "M") -> str:
    """Формирует JSON-отчет о транзакциях за указанный период.

    Функция фильтрует транзакции по дате, рассчитывает расходы и поступления,
    группирует их по категориям и добавляет курсы валют/акций.

    Args:
        df (pd.DataFrame): Датафрейм с транзакциями.
        date (str): Строка с датой в формате 'YYYY-MM-DD' (например, '2020-05-20').
        range_type (str): Тип периода:
            'W' — неделя;
            'M' — месяц (по умолчанию);
            'Y' — год;
            'ALL' — все данные.

    Returns:
        str: JSON-строка с результатами анализа.
    """
    date_obj = datetime.strptime(date, "%Y-%m-%d")
    date_pd = pd.to_datetime(date_obj)

    dates = pd.to_datetime(df["Дата операции"], dayfirst=True)
    if range_type == "W":
        start_date = date_pd - timedelta(days=date_pd.weekday())
    elif range_type == "Y":
        start_date = date_pd.replace(month=1, day=1)
    elif range_type == "ALL":
        start_date = dates.min()
    else:
        start_date = date_pd.replace(day=1)

    mask = (dates >= start_date) & (dates <= date_pd)
    filtered_df = df[mask]

    df_expenses = filtered_df[filtered_df["Сумма операции"] < 0]
    df_income = filtered_df[filtered_df["Сумма операции"] > 0]

    df_main_expenses = df_expenses[~df_expenses["Категория"].isin(["Наличные", "Переводы"])]
    cat_grp_expenses = df_main_expenses.groupby("Категория")
    cat_sum = cat_grp_expenses["Сумма операции"].sum()
    cat_sum_sorted = cat_sum.sort_values(ascending=True)
    cat_top_seven = cat_sum_sorted.head(7)
    cat_rest = cat_sum_sorted.iloc[7:]
    cat_rest_sum = cat_rest.sum()

    expenses_main: list[dict[str, Any]] = []
    for cat, amount in cat_top_seven.items():
        sum_top_expen = int(round(abs(amount)))
        expenses_main.append({"category": cat, "amount": sum_top_expen})
    if cat_rest_sum != 0:
        sum_expenses_rest = int(round(abs(cat_rest_sum)))
        expenses_main.append({"category": "Остальное", "amount": sum_expenses_rest})

    expenses_cash_transfer = df_expenses[df_expenses["Категория"].isin(["Наличные", "Переводы"])]
    expenses_cash_transfer_sum = expenses_cash_transfer.groupby("Категория")["Сумма операции"].sum()
    expenses_cash_transfer_sum_sorted = expenses_cash_transfer_sum.sort_values(ascending=True)

    transfers_and_cash_list = []
    for cat, amount in expenses_cash_transfer_sum_sorted.items():
        sum_transfer = int(round(abs(amount)))
        transfers_and_cash_list.append({"category": cat, "amount": sum_transfer})

    cat_grp_income = df_income.groupby("Категория")
    cat_sum_income = cat_grp_income["Сумма операции"].sum()
    cat_sum_income_sorted = cat_sum_income.sort_values(ascending=False)

    income_main: list[dict[str, Any]] = []
    for cat, amount in cat_sum_income_sorted.items():
        sum_income = int(round(abs(amount)))
        income_main.append({"category": cat, "amount": sum_income})

    df_expenses_sum = df_expenses["Сумма операции"].sum()
    df_expenses_sum_main = int(round(abs(df_expenses_sum)))
    df_income_sum = df_income["Сумма операции"].sum()
    df_income_sum_main = int(round(abs(df_income_sum)))

    root_path = os.path.dirname(os.path.dirname(__file__))
    settings_path = os.path.join(root_path, "user_settings.json")
    settings = load_user_settings(settings_path)
    currency_rates_list = []
    for currency in settings["user_currencies"]:
        get_currency_rates_api = get_currency_rates(currency)
        if get_currency_rates_api is not None:
            currency_rates_list.append({"currency": currency, "rate": get_currency_rates_api})

    user_stocks = settings.get("user_stocks", [])
    if isinstance(user_stocks, list):
        stock_prices_list = get_stock_prices(user_stocks)
    else:
        stock_prices_list = []

    result = {
        "expenses": {
            "total_amount": df_expenses_sum_main,
            "main": expenses_main,
            "transfers_and_cash": transfers_and_cash_list,
        },
        "income": {
            "total_amount": df_income_sum_main,
            "main": income_main,
        },
        "currency_rates": currency_rates_list,
        "stock_prices": stock_prices_list,
    }
    return json.dumps(result, ensure_ascii=False, indent=4)
