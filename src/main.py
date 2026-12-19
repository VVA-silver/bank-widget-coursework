from src.utils import read_excel_transactions
from src.views import generate_events_page_data, generate_main_page_data


def main() -> None:
    """Точка входа в программу."""
    df = read_excel_transactions()
    print("Данные загружены. Количество транзакций:", len(df))

    print("\n=== Главная страница ===")
    print(generate_main_page_data("2021-12-31 23:59:59"))

    print("\n=== События (M) ===")
    print(generate_events_page_data("2021-12-31 23:59:59", "M"))


if __name__ == "__main__":
    main()
