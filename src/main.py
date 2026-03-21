import os

from src.utils import get_xlsx_data, load_user_settings, get_currency_rates, get_stock_prices
from src.views import events
from src.services import investment_bank, cashback_categories
from src.reports import spending_by_weekday

ROOT_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
file_path = os.path.join(ROOT_PATH, "data", "operations.xlsx")

if __name__ == '__main__':
    df = get_xlsx_data(file_path)
    transactions = df.to_dict('records')

    print("--- Страница событий ---")
    result_events = events(df, "2020-05-20")
    print(result_events)

    print("--- Инвесткопилка ---")
    result_invest = investment_bank("2020-05", transactions, 3)
    print(result_invest)

    print("--- Кэшбэк ---")
    result_cashback = cashback_categories(2020, 5, transactions)
    print(result_cashback)

    print("--- Траты по дням ---")
    result_report = spending_by_weekday(df, "2020-05-20", "Супермаркеты")
    print(result_report)