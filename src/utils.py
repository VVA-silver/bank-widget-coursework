import json
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd


def read_excel_transactions(file_path: str | Path = "data/operations.xlsx") -> pd.DataFrame:
    """Читает Excel-файл с транзакциями и возвращает DataFrame."""
    try:
        df = pd.read_excel(file_path)
        return df
    except FileNotFoundError:
        return pd.DataFrame()
    except Exception:
        return pd.DataFrame()


def filter_by_date_range(df: pd.DataFrame, date_str: str) -> pd.DataFrame:
    """Фильтрует транзакции с начала месяца по указанную дату."""
    date = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    start_of_month = date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    df = df.copy()
    df["Дата операции"] = pd.to_datetime(df["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce")
    mask = (df["Дата операции"] >= start_of_month) & (df["Дата операции"] <= date)
    return df[mask].copy()


def get_greeting(date_str: str) -> str:
    """Возвращает приветствие в зависимости от времени суток."""
    hour = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S").hour
    if 6 <= hour < 12:
        return "Доброе утро"
    elif 12 <= hour < 18:
        return "Добрый день"
    elif 18 <= hour < 23:
        return "Добрый вечер"
    else:
        return "Доброй ночи"


def load_user_settings(file_path: str | Path = "user_settings.json") -> dict[str, Any]:
    """Загружает пользовательские настройки валют и акций."""
    try:
        with open(file_path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"user_currencies": [], "user_stocks": []}
