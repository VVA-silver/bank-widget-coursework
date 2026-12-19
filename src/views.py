import json
import os
from datetime import datetime, timedelta
from typing import Any

import pandas as pd
import requests
from dotenv import load_dotenv

from src.utils import filter_by_date_range, get_greeting, load_user_settings, read_excel_transactions

load_dotenv()
API_KEY = os.getenv("API_KEY")
BASE_URL = "https://api.apilayer.com/exchangerates_data"


def get_currency_rates(currencies: list[str]) -> list[dict[str, Any]]:
    """Получает курсы валют к рублю через APILayer."""
    rates = []
    headers = {"apikey": API_KEY or ""}
    for currency in currencies:
        try:
            response = requests.get(
                f"{BASE_URL}/convert",
                headers=headers,
                params={"from": currency, "to": "RUB", "amount": 1},
                timeout=10,
            )
            data = response.json()
            rate = float(data["result"])
            rates.append({"currency": currency, "rate": rate})
        except Exception:
            rates.append({"currency": currency, "rate": 0.0})
    return rates


def get_stock_prices(stocks: list[str]) -> list[dict[str, Any]]:
    """Получает цены акций. При ошибке возвращает 0.0."""
    prices = []
    for stock in stocks:
        try:
            response = requests.get(
                "https://www.alphavantage.co/query",
                params={
                    "function": "GLOBAL_QUOTE",
                    "symbol": stock,
                    "apikey": os.getenv("ALPHA_KEY", API_KEY),
                },
                timeout=10,
            )
            data = response.json()
            price = float(data["Global Quote"]["05. price"])
            prices.append({"stock": stock, "price": price})
        except Exception:
            prices.append({"stock": stock, "price": 0.0})
    return prices


def get_cards_stats(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Статистика по картам: последние 4 цифры, сумма расходов, кешбэк."""
    cards = []
    if "Номер карты" not in df.columns:
        return cards
    for card in df["Номер карты"].dropna().unique():
        card_df = df[df["Номер карты"] == card]
        total_spent = card_df["Сумма платежа"].sum()
        cashback = round(abs(total_spent) / 100, 2)
        cards.append(
            {
                "last_digits": str(card)[-4:],
                "total_spent": float(round(total_spent, 2)),
                "cashback": float(cashback),
            }
        )
    return cards


def get_top_transactions(df: pd.DataFrame, n: int = 5) -> list[dict[str, Any]]:
    """Топ-N транзакций по сумме платежа (по модулю)."""
    if df.empty:
        return []
    df = df.copy()
    df["_abs_amount"] = df["Сумма платежа"].abs()
    top = df.nlargest(n, "_abs_amount")
    result = []
    for _, row in top.iterrows():
        result.append(
            {
                "date": row["Дата операции"].strftime("%d.%m.%Y"),
                "amount": float(row["Сумма платежа"]),
                "category": row["Категория"],
                "description": row["Описание"],
            }
        )
    return result


def generate_main_page_data(date_str: str) -> str:
    """Генерирует JSON-ответ для страницы «Главная»."""
    df = read_excel_transactions()
    df = filter_by_date_range(df, date_str)
    settings = load_user_settings()

    result = {
        "greeting": get_greeting(date_str),
        "cards": get_cards_stats(df),
        "top_transactions": get_top_transactions(df),
        "currency_rates": get_currency_rates(settings["user_currencies"]),
        "stock_prices": get_stock_prices(settings["user_stocks"]),
    }
    return json.dumps(result, ensure_ascii=False, indent=2)


def _period_start(date: datetime, period: str, df: pd.DataFrame) -> datetime:
    if period == "W":
        return date - timedelta(days=date.weekday())
    if period == "M":
        return date.replace(day=1)
    if period == "Y":
        return date.replace(month=1, day=1)
    if period == "ALL":
        min_date = pd.to_datetime(df["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce").min()
        return min_date if pd.notna(min_date) else date
    return date.replace(day=1)


def generate_events_page_data(date_str: str, period: str = "M") -> str:
    """Генерирует JSON-ответ для страницы «События»."""
    df = read_excel_transactions()
    date = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    df["Дата операции"] = pd.to_datetime(df["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce")

    start = _period_start(date, period, df)
    df = df[(df["Дата операции"] >= start) & (df["Дата операции"] <= date)]

    expenses_df = df[df["Сумма платежа"] < 0].copy()
    expenses_df["Сумма"] = expenses_df["Сумма платежа"].abs()
    total_expenses = round(expenses_df["Сумма"].sum())

    category_sums = expenses_df.groupby("Категория")["Сумма"].sum().sort_values(ascending=False)
    top_7 = category_sums.head(7)
    main_categories = [{"category": c, "amount": round(a)} for c, a in top_7.items()]

    other_sum = category_sums.iloc[7:].sum() if len(category_sums) > 7 else 0
    if other_sum > 0:
        main_categories.append({"category": "Остальное", "amount": round(other_sum)})

    transfers_cash = expenses_df[expenses_df["Категория"].isin(["Переводы", "Наличные"])]
    transfers_cash_sums = transfers_cash.groupby("Категория")["Сумма"].sum().sort_values(ascending=False)
    transfers_and_cash = [{"category": c, "amount": round(a)} for c, a in transfers_cash_sums.items()]

    income_df = df[df["Сумма платежа"] > 0].copy()
    total_income = round(income_df["Сумма платежа"].sum())
    income_sums = income_df.groupby("Категория")["Сумма платежа"].sum().sort_values(ascending=False)
    income_main = [{"category": c, "amount": round(a)} for c, a in income_sums.items()]

    settings = load_user_settings()
    result = {
        "expenses": {
            "total_amount": total_expenses,
            "main": main_categories,
            "transfers_and_cash": transfers_and_cash,
        },
        "income": {
            "total_amount": total_income,
            "main": income_main,
        },
        "currency_rates": get_currency_rates(settings["user_currencies"]),
        "stock_prices": get_stock_prices(settings["user_stocks"]),
    }
    return json.dumps(result, ensure_ascii=False, indent=2)
