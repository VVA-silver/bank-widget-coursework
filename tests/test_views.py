import json
from unittest.mock import Mock, patch

import pandas as pd

from src.views import (
    generate_events_page_data,
    generate_main_page_data,
    get_cards_stats,
    get_currency_rates,
    get_stock_prices,
    get_top_transactions,
)


@patch("src.views.requests.get")
def test_get_currency_rates_success(mock_get):
    """Тест успешного получения курса валют."""
    mock_response = Mock()
    mock_response.json.return_value = {"result": 73.21}
    mock_get.return_value = mock_response

    result = get_currency_rates(["USD"])
    assert result == [{"currency": "USD", "rate": 73.21}]


@patch("src.views.requests.get")
def test_get_currency_rates_error(mock_get):
    """Тест ошибки при получении курса валют (возвращает 0.0)."""
    mock_get.side_effect = Exception("API error")

    result = get_currency_rates(["USD"])
    assert result == [{"currency": "USD", "rate": 0.0}]


@patch("src.views.requests.get")
def test_get_stock_prices_success(mock_get):
    """Тест успешного получения цены акции."""
    mock_response = Mock()
    mock_response.json.return_value = {"Global Quote": {"05. price": "150.12"}}
    mock_get.return_value = mock_response

    result = get_stock_prices(["AAPL"])
    assert result == [{"stock": "AAPL", "price": 150.12}]


@patch("src.views.requests.get")
def test_get_stock_prices_error(mock_get):
    """Тест ошибки при получении цены акции (возвращает 0.0)."""
    mock_get.side_effect = Exception("API error")

    result = get_stock_prices(["AAPL"])
    assert result == [{"stock": "AAPL", "price": 0.0}]


def test_get_cards_stats():
    """Тест статистики по картам."""
    df = pd.DataFrame(
        [
            {"Номер карты": "1234567890125814", "Сумма платежа": -1000},
            {"Номер карты": "1234567890125814", "Сумма платежа": -500},
            {"Номер карты": "9876543210987512", "Сумма платежа": -200},
        ]
    )
    result = get_cards_stats(df)
    assert len(result) == 2
    card = next(c for c in result if c["last_digits"] == "5814")
    assert card["total_spent"] == -1500
    assert card["cashback"] == 15.0


def test_get_top_transactions():
    """Тест топ-5 транзакций по сумме платежа."""
    df = pd.DataFrame(
        [
            {
                "Дата операции": pd.Timestamp("2021-12-21"),
                "Сумма платежа": -1198.23,
                "Категория": "Переводы",
                "Описание": "Перевод",
            },
            {
                "Дата операции": pd.Timestamp("2021-12-20"),
                "Сумма платежа": -829.00,
                "Категория": "Супермаркеты",
                "Описание": "Лента",
            },
        ]
    )
    result = get_top_transactions(df, n=2)
    assert len(result) == 2
    assert result[0]["amount"] == -1198.23
    assert result[0]["date"] == "21.12.2021"


@patch("src.views.read_excel_transactions")
@patch("src.views.load_user_settings")
@patch("src.views.get_currency_rates", return_value=[{"currency": "USD", "rate": 73.21}])
@patch("src.views.get_stock_prices", return_value=[{"stock": "AAPL", "price": 150.12}])
def test_generate_main_page_data(_stock, _curr, mock_settings, mock_read_excel):
    """Тест генерации JSON для главной страницы."""
    mock_read_excel.return_value = pd.DataFrame(
        [
            {
                "Дата операции": pd.Timestamp("2021-12-21"),
                "Номер карты": "1234567890125814",
                "Сумма платежа": -1000,
                "Категория": "Переводы",
                "Описание": "Перевод",
            }
        ]
    )
    mock_settings.return_value = {
        "user_currencies": ["USD"],
        "user_stocks": ["AAPL"],
    }

    result = json.loads(generate_main_page_data("2021-12-31 23:59:59"))
    assert "greeting" in result
    assert "cards" in result
    assert "top_transactions" in result
    assert "currency_rates" in result
    assert "stock_prices" in result


@patch("src.views.read_excel_transactions")
@patch("src.views.load_user_settings")
@patch("src.views.get_currency_rates", return_value=[{"currency": "USD", "rate": 73.21}])
@patch("src.views.get_stock_prices", return_value=[{"stock": "AAPL", "price": 150.12}])
def test_generate_events_page_data_month(_stock, _curr, mock_settings, mock_read_excel):
    """Тест генерации JSON для страницы «События» (месяц)."""
    mock_read_excel.return_value = pd.DataFrame(
        [
            {
                "Дата операции": pd.Timestamp("2021-12-21"),
                "Сумма платежа": -1000,
                "Категория": "Супермаркеты",
                "Описание": "Лента",
            },
            {
                "Дата операции": pd.Timestamp("2021-12-20"),
                "Сумма платежа": 2000,
                "Категория": "Пополнение",
                "Описание": "Зарплата",
            },
            {
                "Дата операции": pd.Timestamp("2021-12-19"),
                "Сумма платежа": -300,
                "Категория": "Переводы",
                "Описание": "Перевод другу",
            },
        ]
    )
    mock_settings.return_value = {
        "user_currencies": ["USD"],
        "user_stocks": ["AAPL"],
    }

    result = json.loads(generate_events_page_data("2021-12-31 23:59:59", "M"))
    assert "expenses" in result
    assert "income" in result
    assert result["expenses"]["total_amount"] == 1300
    assert result["income"]["total_amount"] == 2000


@patch("src.views.read_excel_transactions")
@patch("src.views.load_user_settings")
@patch("src.views.get_currency_rates", return_value=[{"currency": "USD", "rate": 73.21}])
@patch("src.views.get_stock_prices", return_value=[{"stock": "AAPL", "price": 150.12}])
def test_generate_events_page_data_all(_stock, _curr, mock_settings, mock_read_excel):
    """Тест генерации JSON для страницы «События» (ALL)."""
    mock_read_excel.return_value = pd.DataFrame(
        [
            {
                "Дата операции": pd.Timestamp("2021-12-21"),
                "Сумма платежа": -1000,
                "Категория": "Супермаркеты",
                "Описание": "Лента",
            }
        ]
    )
    mock_settings.return_value = {
        "user_currencies": ["USD"],
        "user_stocks": ["AAPL"],
    }

    result = json.loads(generate_events_page_data("2021-12-31 23:59:59", "ALL"))
    assert "expenses" in result
