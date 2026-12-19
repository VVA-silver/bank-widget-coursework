import json
import re
from datetime import datetime
from typing import Any


def analyze_cashback_categories(data: list[dict[str, Any]], year: int, month: int) -> str:
    """Анализирует выгодность категорий для повышенного кешбэка."""
    filtered = []
    for item in data:
        try:
            date = datetime.strptime(item["Дата операции"], "%d.%m.%Y %H:%M:%S")
        except (KeyError, ValueError):
            continue
        if date.year == year and date.month == month and item.get("Сумма платежа", 0) < 0:
            filtered.append(item)

    category_totals: dict[str, float] = {}
    for item in filtered:
        cat = item.get("Категория", "Без категории")
        amount = abs(item.get("Сумма платежа", 0))
        category_totals[cat] = category_totals.get(cat, 0) + amount

    result = {cat: round(total / 100) for cat, total in category_totals.items()}
    return json.dumps(result, ensure_ascii=False, indent=2)


def investment_bank(month: str, transactions: list[dict[str, Any]], limit: int) -> float:
    """Сумма, которую можно отложить в «Инвесткопилку»."""
    total = 0.0
    for tx in transactions:
        date = str(tx.get("Дата операции", ""))
        if date[:7] != month:
            continue
        amount = abs(float(tx.get("Сумма операции", 0)))
        if amount == 0:
            continue
        rounded = ((amount + limit - 1) // limit) * limit
        total += rounded - amount
    return round(total, 2)


def simple_search(transactions: list[dict[str, Any]], query: str) -> str:
    """Поиск по подстроке в описании или категории (регистронезависимый)."""
    q = query.lower()
    result = []
    for tx in transactions:
        desc = str(tx.get("Описание", "")).lower()
        cat = str(tx.get("Категория", "")).lower()
        if q in desc or q in cat:
            result.append(tx)
    return json.dumps(result, ensure_ascii=False, indent=2)


PHONE_PATTERN = re.compile(r"(?:\+7|8)[\s\-]*\(?\d{3}\)?[\s\-]*\d{2}[\s\-]*\d{2}[\s\-]*\d{2}")


def search_phone_numbers(transactions: list[dict[str, Any]]) -> str:
    """Возвращает JSON с транзакциями, содержащими мобильные номера."""
    result = []
    for tx in transactions:
        if PHONE_PATTERN.search(str(tx.get("Описание", ""))):
            result.append(tx)
    return json.dumps(result, ensure_ascii=False, indent=2)


NAME_PATTERN = re.compile(r"[А-ЯЁ][а-яё]+\s+[А-ЯЁ]\.")


def search_physical_transfers(transactions: list[dict[str, Any]]) -> str:
    """Переводы физлицам: категория «Переводы» + имя и первая буква фамилии."""
    result = []
    for tx in transactions:
        if tx.get("Категория") != "Переводы":
            continue
        if NAME_PATTERN.search(str(tx.get("Описание", ""))):
            result.append(tx)
    return json.dumps(result, ensure_ascii=False, indent=2)
