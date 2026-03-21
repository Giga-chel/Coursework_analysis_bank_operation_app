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
