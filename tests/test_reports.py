import json
import pytest
from unittest.mock import patch, mock_open
from src.reports import spending_by_weekday


def test_spending_by_weekday_logic(test_transactions_df):

    json_result = spending_by_weekday(test_transactions_df, "2020-05-20")
    data = json.loads(json_result)

    assert data["Рабочие дни"] == 216.67
    assert data["Выходные дни"] == 0.0

