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


@patch("src.utils.requests.get")
@patch("src.utils.os.getenv", return_value="test_api_key")
def test_get_currency_rates_success(mock_getenv, mock_get):
    mock_response = mock_get.return_value
    mock_response.status_code = 200
    mock_response.json.return_value = {"rates": {"RUB": 75.5}}

    result = get_currency_rates("USD")

    assert result == 75.5
    mock_get.assert_called_once()


@patch("src.utils.requests.get")
@patch("src.utils.os.getenv", return_value="test_api_key")
def test_get_currency_rates_api_error(mock_getenv, mock_get):
    mock_response = mock_get.return_value
    mock_response.status_code = 500
    mock_response.text = "Server Error"

    result = get_currency_rates("EUR")

    assert result is None


@patch("src.utils.requests.get")
@patch("src.utils.os.getenv", return_value="test_api_key")
def test_get_stock_prices_success(mock_getenv, mock_get):
    mock_response = mock_get.return_value
    mock_response.status_code = 200
    mock_response.json.return_value = {"close": 150.0}

    symbols = ["AAPL"]
    result = get_stock_prices(symbols)

    assert len(result) == 1
    assert result[0] == {"symbol": "AAPL", "price": 150.0}


@patch("src.utils.requests.get")
@patch("src.utils.os.getenv", return_value="test_api_key")
def test_get_stock_prices_partial_fail(mock_getenv, mock_get):
    mock_response = mock_get.return_value
    mock_response.status_code = 200
    mock_response.json.return_value = {"message": "Invalid symbol"}

    symbols = ["INVALID"]
    result = get_stock_prices(symbols)

    assert result == []
