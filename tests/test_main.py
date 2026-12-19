from unittest.mock import patch

from src import main as main_module


def test_main_runs():
    with patch("src.main.read_excel_transactions"), patch(
        "src.main.generate_main_page_data", return_value="{}"
    ), patch("src.main.generate_events_page_data", return_value="{}"):
        main_module.main()
