import json
from unittest.mock import patch

import pytest

from src.views import events


@patch("src.views.get_stock_prices")
@patch("src.views.get_currency_rates")
def test_events_date_filtering(mock_get_currency, mock_get_stocks, test_transactions_df):
    mock_get_currency.return_value = 75.0
    mock_get_stocks.return_value = [{"symbol": "AMZN", "price": 100}]

    json_result = events(test_transactions_df, "2020-05-20", "M")

    data = json.loads(json_result)

    assert data["expenses"]["total_amount"] == 600

    categories = [item["category"] for item in data["expenses"]["main"]]
    assert "Кафе" not in categories
    assert "Супермаркеты" in categories


@patch("src.views.get_stock_prices")
@patch("src.views.get_currency_rates")
def test_events_expenses_split(mock_get_currency, mock_get_stocks, test_transactions_df):
    mock_get_currency.return_value = 75.0
    mock_get_stocks.return_value = []

    json_result = events(test_transactions_df, "2020-05-20", "M")
    data = json.loads(json_result)

    transfers_list = data["expenses"]["transfers_and_cash"]

    categories_in_transfers = [item["category"] for item in transfers_list]
    assert "Переводы" in categories_in_transfers

    for item in transfers_list:
        if item["category"] == "Переводы":
            assert item["amount"] == 500

    main_categories = [item["category"] for item in data["expenses"]["main"]]
    assert "Переводы" not in main_categories


@pytest.mark.parametrize(
    "range_type, expected_sum",
    [
        ("M", 600),
        ("ALL", 650),
    ],
)
@patch("src.views.get_stock_prices")
@patch("src.views.get_currency_rates")
def test_events_ranges(mock_get_currency, mock_get_stocks, test_transactions_df, range_type, expected_sum):
    mock_get_currency.return_value = 75.0
    mock_get_stocks.return_value = []

    result = events(test_transactions_df, "2020-05-20", range_type)
    data = json.loads(result)

    assert data["expenses"]["total_amount"] == expected_sum
