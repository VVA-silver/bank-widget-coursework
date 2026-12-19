from src.utils import get_greeting


def test_greeting_morning():
    assert get_greeting("2024-01-01 08:00:00") == "Доброе утро"


def test_greeting_day():
    assert get_greeting("2024-01-01 14:00:00") == "Добрый день"


def test_greeting_evening():
    assert get_greeting("2024-01-01 20:00:00") == "Добрый вечер"


def test_greeting_night():
    assert get_greeting("2024-01-01 02:00:00") == "Доброй ночи"
