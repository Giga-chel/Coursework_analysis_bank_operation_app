import json
import pytest
from src.services import investment_bank, cashback_categories


def test_investment_bank_calc(test_transactions_list):
    result_json = investment_bank("2020-05", test_transactions_list, limit=100)
    result = json.loads(result_json)

    assert result["investment_bank"] == 80.0

