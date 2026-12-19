"""Чиста логіка: звичайний pytest, без Streamlit."""

import pandas as pd
import pytest

from bread_data import (change_by_oblast, csv_name, filter_prices, find_data_dir, kpis,
                        missing_oblasts, num, read_prices)

BREAD = "Bread (first grade flour)"


@pytest.fixture(scope="module")
def prices():
    return read_prices()


def test_data_dir_found_from_project_folder():
    assert (find_data_dir() / "wfp_food_prices_ukr.csv").exists()


def test_only_regional_markets_from_2019(prices):
    assert prices["date"].min() >= pd.Timestamp("2019-01-01")
    assert prices["oblast"].notna().all()
    assert "National Average" not in set(prices["market"])


def test_empty_oblast_list_means_all(prices):
    all_rows = filter_prices(prices, BREAD, [], (2021, 2025))
    assert all_rows["oblast"].nunique() == 24
    lviv = filter_prices(prices, BREAD, ["Львівська"], (2021, 2025))
    assert set(lviv["oblast"]) == {"Львівська"}


def test_change_drops_oblasts_without_both_years(prices):
    filtered = filter_prices(prices, BREAD, [], (2021, 2025))
    table = change_by_oblast(filtered, (2021, 2025))
    assert len(table) == 21
    assert missing_oblasts(filtered, table) == ["Донецька", "Луганська", "Одеська"]
    assert table["change_pct"].is_monotonic_decreasing


def test_bread_leader_2021_2025(prices):
    table = change_by_oblast(filter_prices(prices, BREAD, [], (2021, 2025)), (2021, 2025))
    k = kpis(table)
    assert k["leader"] == "Херсонська"
    assert round(k["leader_pct"], 1) == 149.7


def test_single_year_gives_empty_table(prices):
    filtered = filter_prices(prices, BREAD, [], (2025, 2025))
    assert change_by_oblast(filtered, (2025, 2025)).empty


def test_kpis_of_empty_table():
    empty = pd.DataFrame(columns=["oblast", "price_first", "price_last", "change_pct"])
    assert kpis(empty)["oblasts"] == 0


def test_formatting():
    assert num(45.0838, 2) == "45,08"
    assert num(93.59, sign=True) == "+93,6"
    assert csv_name("Bread (rye)", (2021, 2025)) == "bread_rye_2021_2025.csv"
