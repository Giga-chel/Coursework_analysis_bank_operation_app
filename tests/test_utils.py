import pytest
import pandas as pd
from unittest.mock import patch, mock_open
from src.utils import get_xlsx_data, load_user_settings, get_currency_rates, get_stock_prices


def test_get_xlsx_data_success():
    dummy_df = pd.DataFrame({"A": [1, 2], "B": [3, 4]})

    with patch("pandas.read_excel", return_value=dummy_df) as mock_read:
        result = get_xlsx_data("fake_path.xlsx")

        mock_read.assert_called_once_with("fake_path.xlsx")
        assert not result.empty
        assert list(result.columns) == ["A", "B"]


def test_get_xlsx_data_error():
    # Тестируем обработку ошибки при чтении
    with patch("pandas.read_excel", side_effect=FileNotFoundError("Error")):
        result = get_xlsx_data("non_existent.xlsx")

        assert result.empty


def test_load_user_settings_success():
    mock_data = '{"user_currencies": ["USD"], "user_stocks": ["AAPL"]}'
    with patch("builtins.open", mock_open(read_data=mock_data)):
        result = load_user_settings("fake_settings.json")

        assert result == {"user_currencies": ["USD"], "user_stocks": ["AAPL"]}


def test_load_user_settings_error():
    with patch("builtins.open", side_effect=FileNotFoundError):
        result = load_user_settings("bad_path.json")

        assert result == {}
