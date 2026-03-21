import pytest
import pandas as pd

@pytest.fixture
def test_transactions_df() -> pd.DataFrame:
    data = {
    "Дата операции": ["2020-05-20", "2020-05-15", "2020-05-10", "2020-04-01"],
    "Сумма операции": [-100.0, -500.0, 1000.0, -50.0],
    "Категория": ["Супермаркеты", "Переводы", "Зарплата", "Кафе"],
    }
    return pd.DataFrame(data)

@pytest.fixture
def test_transactions_list() -> list:
    transactions = [
        {"Дата операции": "2020-05-10", "Сумма операции": -150.0, "Кэшбэк": 5.0, "Категория": "Такси"},
        {"Дата операции": "2020-05-15", "Сумма операции": -70.0, "Кэшбэк": 0.0, "Категория": "Кафе"},
        {"Дата операции": "2020-06-01", "Сумма операции": -100.0, "Кэшбэк": 1.0, "Категория": "Другое"},
    ]
    return transactions

@pytest.fixture
def mock_user_settings():
    settings_dict = {
        "user_currencies": ["EUR", "RUB"],
        "user_stocks": ["AMZN", "GOOGL", "MSFT"]
    }
    return settings_dict
