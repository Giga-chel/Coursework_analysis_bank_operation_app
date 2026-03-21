import pandas as pd
import logging
import json
import os
import requests

from dotenv import load_dotenv
from typing import Union, List, Dict

load_dotenv()

app_logger = logging.getLogger(__name__)
os.makedirs("logs", exist_ok=True)
file_handler = logging.FileHandler("logs/utils.log", "w", encoding="utf-8")
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(formatter)
app_logger.addHandler(file_handler)
app_logger.setLevel(logging.DEBUG)

def get_xlsx_data(file_path: str) -> pd.DataFrame:
    """Функция принимающая путь к файлу для чтения .xlsx и возврат к DataFrame"""
    try:
        df = pd.read_excel(file_path)
        df.columns = df.columns.str.strip()
    except Exception as e:
        app_logger.error(f"Ошибка при чтении файла: {e}")
        df = pd.DataFrame()
    return df

def load_user_settings(file_path: str) -> dict[str, Union[List, str]]:
    """Функция возвращающая словарь из библиотеки json"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        app_logger.error(f"Ошибка при чтении файла: {e}")
        data = {}
    return data

def get_currency_rates(currency: str) -> Union[float, None]:
    """Функция делающая запрос курс валют"""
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
            rate = result["rates"]["RUB"]
            return rate
        else:
            app_logger.error(f"Ошибка API: {status_code}. Ответ: {response.txt}")
            return None

    except Exception as e:
        app_logger.error(f"Исключение при запросе курса: {e}")
        return None

def get_stock_prices(symbols: list[str]) -> list[dict]:
    """Функция делающая запрос акций"""
    stock_prices_list = []
    for symbol in symbols:
        url = "https://api.twelvedata.com/quote"
        api_key = os.getenv("TW_DATA_KEY")
        payload = {"symbol": symbol}
        headers = {"apikey": api_key}

        try:
            response = requests.get(url, headers=headers, params=payload)
            status_code = response.status_code

            if status_code == 200 and "close" in result:
                result = response.json()
                if "close" in result:
                    print(f"Ответ API для {symbol}:", result)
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
