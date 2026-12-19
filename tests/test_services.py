import json

from src.services import (
    analyze_cashback_categories,
    investment_bank,
    search_phone_numbers,
    search_physical_transfers,
    simple_search,
)


def test_investment_bank():
    transactions = [
        {"Дата операции": "2024-01-15", "Сумма операции": 1712},
        {"Дата операции": "2024-02-10", "Сумма операции": 500},
    ]
    assert investment_bank("2024-01", transactions, 50) == 38.0


def test_simple_search():
    tx = [{"Описание": "Лента", "Категория": "Супермаркеты"}]
    result = json.loads(simple_search(tx, "лент"))
    assert len(result) == 1


def test_phone_search():
    tx = [
        {"Описание": "Я МТС +7 921 11-22-33"},
        {"Описание": "Обычная покупка"},
    ]
    result = json.loads(search_phone_numbers(tx))
    assert len(result) == 1


def test_physical_transfers():
    tx = [
        {"Категория": "Переводы", "Описание": "Валерий А."},
        {"Категория": "Супермаркеты", "Описание": "Лента"},
    ]
    result = json.loads(search_physical_transfers(tx))
    assert len(result) == 1


def test_cashback_categories():
    tx = [
        {"Дата операции": "15.01.2024 10:00:00", "Сумма платежа": -10000, "Категория": "Супермаркеты"},
        {"Дата операции": "20.01.2024 10:00:00", "Сумма платежа": -5000, "Категория": "Фастфуд"},
    ]
    result = json.loads(analyze_cashback_categories(tx, 2024, 1))
    assert result["Супермаркеты"] == 100
