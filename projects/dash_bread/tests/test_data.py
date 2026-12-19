"""Шар даних: звичайні функції pandas, без Dash."""
import pandas as pd

import data


def test_data_dir_is_found_from_the_project_folder():
    assert (data.find_data_dir() / data.PRICES_FILE).exists()


def test_prices_are_regional_and_food_only():
    prices = data.load_prices()
    assert prices["admin1"].notna().all()
    assert "non-food" not in set(prices["category"])
    assert data.load_prices() is prices          # lru_cache: той самий об'єкт, CSV не читається вдруге


def test_milk_has_two_units_sugar_one():
    assert data.units_for("Milk") == ["KG", "L"]
    assert data.units_for("Sugar") == ["KG"]


def test_years_filter():
    prices = data.select_prices("Sugar", "KG", [2020, 2021])
    assert set(prices["date"].dt.year) == {2020, 2021}


def test_kpis_for_default_bread():
    k = data.kpis(data.select_prices(data.DEFAULT_COMMODITY, data.DEFAULT_UNIT))
    assert k["date"] == pd.Timestamp("2026-08-15")
    assert k["median"] == 55.82
    assert k["top_market"] == "Khmelnytskiy"
    assert round(k["change_pct"], 1) == 19.6


def test_kpis_empty_selection():
    assert data.kpis(data.select_prices("Sugar", "L")) == {}


def test_rates_have_one_row_per_month():
    months = data.load_rates()["date"].dt.to_period("M")
    assert not months.duplicated().any()        # без рядків «Annual value»


def test_price_vs_rate_starts_at_100():
    both = data.price_vs_rate(data.DEFAULT_COMMODITY, data.DEFAULT_UNIT)
    assert both.iloc[0][["ціна", "курс"]].tolist() == [100.0, 100.0]
