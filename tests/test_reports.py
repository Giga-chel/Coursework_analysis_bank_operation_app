import json
import pytest
import pandas as pd
from unittest.mock import patch, mock_open
from src.reports import spending_by_weekday, report_to_file

@report_to_file
def simple_func():
    return {"status": "ok"}

@patch("builtins.open", new_callable=mock_open)
def test_decorator_no_args(mock_file):
    result = simple_func()
    assert result == {"status": "ok"}
    mock_file.assert_called_with("simple_func.json", "w", encoding="utf-8")

@report_to_file("custom_name.json")
def func_with_arg():
    return "test"

@patch("builtins.open", new_callable=mock_open)
def test_decorator_with_args(mock_file):
    result = func_with_arg()
    assert result == "test"
    mock_file.assert_called_with("custom_name.json", "w", encoding="utf-8")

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
