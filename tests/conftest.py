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

