import json
from typing import Any

from src.services import cashback_categories, investment_bank


def test_investment_bank_calc(test_transactions_list: list[dict[str, Any]]) -> None:
    result_json = investment_bank("2020-05", test_transactions_list, limit=100)
    result = json.loads(result_json)

    assert result["investment_bank"] == 80.0


def test_investment_bank_bad_data():
    bad_transactions = [{"Дата операции": "2020-05-10", "Сумма операции": "не_число"}]
    result_json = investment_bank("2020-05", bad_transactions, limit=10)
    result = json.loads(result_json)

    assert result["investment_bank"] == 0.0


def test_investment_bank_wrong_month(test_transactions_list: list[dict[str, Any]]) -> None:
    result_json = investment_bank("2020-01", test_transactions_list, limit=100)
    result = json.loads(result_json)

    assert result["investment_bank"] == 0.0


def test_cashback_filter(test_transactions_list: list[dict[str, Any]]) -> None:
    result_json = cashback_categories(2020, 5, test_transactions_list)
    result = json.loads(result_json)

    assert "Такси" in result
    assert result["Такси"] == 5.0
    assert "Другое" not in result


def test_cashback_missing_keys():
    transactions = [{"Дата операции": "2020-05-10", "Сумма операции": -100}]
    result_json = cashback_categories(2020, 5, transactions)
    result = json.loads(result_json)
    assert result == {}
