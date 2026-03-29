import os

from src.reports import spending_by_weekday
from src.services import cashback_categories, investment_bank
from src.utils import get_xlsx_data
from src.views import events

ROOT_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
file_path = os.path.join(ROOT_PATH, "data", "operations.xlsx")


def main() -> None:
    """Основная функция запуска приложения.

    Загружает данные, вызывает функции формирования отчетов,
    сервисов и выводит результаты в консоль.
    """
    df = get_xlsx_data(file_path)
    transactions = df.to_dict("records")

    if not df.empty:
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
    else:
        print("Данные не загружены.")


if __name__ == "__main__":
    main()
