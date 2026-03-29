from unittest.mock import MagicMock, patch

from src.main import main


@patch("src.main.spending_by_weekday")
@patch("src.main.cashback_categories")
@patch("src.main.investment_bank")
@patch("src.main.events")
@patch("src.main.get_xlsx_data")
def test_main_runs_successfully(mock_get_xlsx, mock_events, mock_invest, mock_cashback, mock_spending):
    mock_df = MagicMock()
    mock_df.empty = False
    mock_df.to_dict.return_value = []

    mock_get_xlsx.return_value = mock_df

    mock_events.return_value = "{}"
    mock_invest.return_value = "{}"
    mock_cashback.return_value = "{}"
    mock_spending.return_value = "{}"

    main()

    assert mock_get_xlsx.called
    assert mock_events.called
    assert mock_invest.called
    assert mock_cashback.called
    assert mock_spending.called
