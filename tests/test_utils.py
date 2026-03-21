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

