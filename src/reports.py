import functools
import json
import os
from datetime import datetime, timedelta
from typing import Callable

import pandas as pd


def report_to_file(filename: str | None = None) -> Callable:
    """Декоратор: сохраняет результат функции-отчёта в файл."""

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            fname = filename or f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            os.makedirs("data", exist_ok=True)
            path = os.path.join("data", fname)
            if hasattr(result, "to_json"):
                content = result.to_json(orient="records", force_ascii=False, indent=2)
            elif isinstance(result, str):
                content = result
            else:
                content = json.dumps(result, ensure_ascii=False, indent=2)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return result

        return wrapper

    return decorator


@report_to_file("spending_by_category.json")
def spending_by_category(transactions: pd.DataFrame, category: str, date: str | None = None) -> pd.DataFrame:
    """Траты по категории за последние 3 месяца."""
    dt = datetime.now() if date is None else datetime.strptime(date, "%Y-%m-%d %H:%M:%S")
    start = dt - timedelta(days=90)
    df = transactions.copy()
    df["Дата операции"] = pd.to_datetime(df["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce")
    mask = (
        (df["Дата операции"] >= start)
        & (df["Дата операции"] <= dt)
        & (df["Категория"] == category)
        & (df["Сумма платежа"] < 0)
    )
    return df[mask]


@report_to_file("spending_by_weekday.json")
def spending_by_weekday(transactions: pd.DataFrame, date: str | None = None) -> pd.DataFrame:
    """Средние траты по дням недели за последние 3 месяца."""
    dt = datetime.now() if date is None else datetime.strptime(date, "%Y-%m-%d %H:%M:%S")
    start = dt - timedelta(days=90)
    df = transactions.copy()
    df["Дата операции"] = pd.to_datetime(df["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce")
    df = df[(df["Дата операции"] >= start) & (df["Дата операции"] <= dt) & (df["Сумма платежа"] < 0)]
    df["День недели"] = df["Дата операции"].dt.day_name()
    return df.groupby("День недели")["Сумма платежа"].mean().abs().reset_index()


@report_to_file("spending_by_workday.json")
def spending_by_workday(transactions: pd.DataFrame, date: str | None = None) -> pd.DataFrame:
    """Средние траты в рабочий и выходной день за последние 3 месяца."""
    dt = datetime.now() if date is None else datetime.strptime(date, "%Y-%m-%d %H:%M:%S")
    start = dt - timedelta(days=90)
    df = transactions.copy()
    df["Дата операции"] = pd.to_datetime(df["Дата операции"], format="%d.%m.%Y %H:%M:%S", errors="coerce")
    df = df[(df["Дата операции"] >= start) & (df["Дата операции"] <= dt) & (df["Сумма платежа"] < 0)]
    df["Тип дня"] = df["Дата операции"].dt.weekday.apply(lambda x: "Выходной" if x >= 5 else "Рабочий")
    return df.groupby("Тип дня")["Сумма платежа"].mean().abs().reset_index()
