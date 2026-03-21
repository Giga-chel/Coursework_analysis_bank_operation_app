from __future__ import annotations

import json
import logging
import os

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

app_logger = logging.getLogger(__name__)
os.makedirs("logs", exist_ok=True)
file_handler = logging.FileHandler("logs/utils.log", "w", encoding="utf-8")
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(formatter)
app_logger.addHandler(file_handler)
app_logger.setLevel(logging.DEBUG)


def get_xlsx_data(file_path: str) -> pd.DataFrame:
    """Считывает данные из Excel-файла и возвращает DataFrame.

        Args:
            file_path (str): Путь к файлу Excel (.xlsx).

        Returns:
            pd.DataFrame: Датафрейм с очищенными названиями колонок.
                          Возвращает пустой DataFrame в случае ошибки чтения.
        """
    try:
        df = pd.read_excel(file_path)
        df.columns = df.columns.str.strip()
    except Exception as e:
        app_logger.error(f"Ошибка при чтении файла: {e}")
        df = pd.DataFrame()
    return df


def load_user_settings(file_path: str) -> dict[str, list[str] | str]:
    """Загружает пользовательские настройки из JSON-файла.

        Args:
            file_path (str): Путь к файлу настроек (например, user_settings.json).

        Returns:
            dict[str, list[str] | str]: Словарь с настройками пользователя.
                                         Возвращает пустой словарь при ошибке.
        """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data: dict[str, list[str] | str] = json.load(f)
    except Exception as e:
        app_logger.error(f"Ошибка при чтении файла: {e}")
        data = {}
    return data


def get_currency_rates(currency: str) -> float | None:
    """Получает текущий курс валюты по отношению к рублю через внешний API.

    Args:
        currency (str): Код валюты (например, 'USD', 'EUR').

    Returns:
        float | None: Курс валюты. Возвращает None, если API вернул ошибку
                      или произошла ошибка соединения.
    """
    url = "https://api.apilayer.com/exchangerates_data/latest"
    api_key = os.getenv("API_KEY")
    payload = {"base": currency, "symbols": "RUB"}
    headers = {"apikey": api_key}
    app_logger.info(f"Запрос курса для {currency}...")

    try:
        response = requests.get(url, headers=headers, params=payload)
        status_code = response.status_code

        if status_code == 200:
            result = response.json()
            rate = float(result["rates"]["RUB"])
            return rate
        else:
            app_logger.error(f"Ошибка API: {status_code}. Ответ: {response.text}")
            return None

    except Exception as e:
        app_logger.error(f"Исключение при запросе курса: {e}")
        return None


def get_stock_prices(symbols: list[str]) -> list[dict]:
    """Получает текущие цены на акции через внешний API.

    Args:
        symbols (list[str]): Список тикеров акций (например, ['AAPL', 'GOOGL']).

    Returns:
        list[dict]: Список словарей с ключами 'symbol' и 'price'.
                    Пустой список, если ни одна цена не получена.
    """
    stock_prices_list = []
    for symbol in symbols:
        url = "https://api.twelvedata.com/quote"
        api_key = os.getenv("TW_DATA_KEY")
        payload = {"symbol": symbol}
        headers = {"apikey": api_key}

        try:
            response = requests.get(url, headers=headers, params=payload)
            status_code = response.status_code
            result = response.json()

            if status_code == 200:
                if "close" in result:
                    price = result["close"]
                    stock_data = {"symbol": symbol, "price": price}
                    app_logger.info(f"Успешно получена цена для {symbol}: {price}")
                    stock_prices_list.append(stock_data)
                else:
                    app_logger.warning(f"Нет ключа 'close' в ответе для {symbol}: {result}")
            else:
                app_logger.warning(f"Ошибка API: {status_code}. Ответ: {response.text}")
                continue

        except Exception as e:
            app_logger.error(f"Ошибка при запросе акций {symbol}: {e}")

    return stock_prices_list
