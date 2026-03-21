import json
import pytest
import pandas as pd
from unittest.mock import patch, mock_open
from src.reports import spending_by_weekday


def test_spending_by_weekday_logic(test_transactions_df):

    json_result = spending_by_weekday(test_transactions_df, "2020-05-20")
    data = json.loads(json_result)

    assert data["Рабочие дни"] == 216.67
    assert data["Выходные дни"] == 0.0

def test_spending_by_weekday_empty():
    empty_df = pd.DataFrame(columns=["Дата операции", "Сумма операции", "Категория"])
    json_result = spending_by_weekday(empty_df, "2020-05-20")
    data = json.loads(json_result)
    assert data["Рабочие дни"] == 0.0
    assert data["Выходные дни"] == 0.0

@patch("builtins.open", new_callable=mock_open)
def test_decorator_writes_file(mock_open_file, test_transactions_df):
    spending_by_weekday(test_transactions_df, "2020-05-20")

    assert mock_open_file.called
    handle = mock_open_file()
    assert handle.write.called
