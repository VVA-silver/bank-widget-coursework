import pandas as pd

from src.reports import spending_by_category, spending_by_weekday, spending_by_workday


def _sample_df():
    return pd.DataFrame(
        [
            {"Дата операции": "15.01.2024 10:00:00", "Категория": "Супермаркеты", "Сумма платежа": -1000},
            {"Дата операции": "20.01.2024 10:00:00", "Категория": "Фастфуд", "Сумма платежа": -500},
            {"Дата операции": "21.01.2024 10:00:00", "Категория": "Супермаркеты", "Сумма платежа": 2000},
        ]
    )


def test_spending_by_category():
    df = _sample_df()
    result = spending_by_category(df, "Супермаркеты", "2024-02-01 00:00:00")
    assert len(result) == 1


def test_spending_by_weekday():
    df = _sample_df()
    result = spending_by_weekday(df, "2024-02-01 00:00:00")
    assert not result.empty


def test_spending_by_workday():
    df = _sample_df()
    result = spending_by_workday(df, "2024-02-01 00:00:00")
    assert not result.empty
