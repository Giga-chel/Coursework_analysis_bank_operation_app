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
    except Exception as e:
        app_logger.error(f"Ошибка при чтении файла: {e}")
        df = pd.DataFrame()
    return df

def load_user_settings(file_path: str) -> dict[str, Union[List, str]]:
    """Функция возвращающая словарь из библиотеки json"""
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

def get_currency_rates(currency: str) -> Union[float, None]:
    """Функция делающая запрос курс валют"""
    url = "https://api.apilayer.com/exchangerates_data/latest"
    api_key = os.getenv("API_KEY")
    payload = {"base": currency, "symbols": "RUB"}
    headers = {"apikey": api_key}
    app_logger.info(f"Запрос курса для {currency}...")
    response = requests.get(url, headers=headers, params=payload)

    status_code = response.status_code
    result = response.json()
    if status_code == 200:
        rate = result["rates"]["RUB"]
        result = rate
        return result
    else:
        app_logger.error(f"Ошибка API: {status_code}, {result}")
        return None
