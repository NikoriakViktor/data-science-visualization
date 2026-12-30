"""Callbacks — це звичайні функції: викликаємо їх напряму, без браузера."""
import importlib
from pathlib import Path

import pytest
from dash.exceptions import PreventUpdate

import app as final_app  # noqa: F401  — створює Dash(use_pages=True) і реєструє сторінки
import data
from pages import home, kurs

SELECTION = {"commodity": data.DEFAULT_COMMODITY, "unit": "KG", "years": [2014, 2026]}
STEPS = sorted(p.stem for p in Path(__file__).resolve().parents[1].glob("step_*.py"))


@pytest.mark.parametrize("name", STEPS)
def test_every_step_builds_its_layout(name):
    module = importlib.import_module(name)
    assert module.app.layout is not None


def test_step_05_callback_returns_figure_for_sugar():
    step = importlib.import_module("step_05_callback")
    fig = step.update_trend("Sugar")
    assert fig.layout.title.text.startswith("Цукор: медіана")


def test_step_06_prevent_update_when_dropdown_cleared():
    step = importlib.import_module("step_06_state")
    with pytest.raises(PreventUpdate):
        step.update_trend(1, None, [2014, 2026])
    fig, message = step.update_trend(1, "Sugar", [2024, 2026])
    assert message.startswith("Натискань: 1. Показано 2024–2026")


def test_step_07_chain_milk_in_litres():
    step = importlib.import_module("step_07_chain")
    assert step.update_units("Milk", "KG") == (["KG", "L"], "KG")
    fig = step.update_trend("L", 0, "Milk", [2014, 2026])
    assert fig.layout.title.text.startswith("Молоко: медіана 18.52 грн/л")


def test_step_08_one_callback_two_outputs():
    step = importlib.import_module("step_08_kpi")
    fig, cards = step.update_dashboard("KG", 0, data.DEFAULT_COMMODITY, [2014, 2026])
    assert len(cards) == 4
    assert fig.layout.title.text.startswith("Хліб (борошно 1 ґатунку)")


def test_step_09_store_and_tabs():
    step = importlib.import_module("step_09_tabs_store")
    selection = step.save_selection("L", 1, "Oil (sunflower)", [2014, 2026])
    fig = step.update_graph("markets", selection)
    assert fig.layout.title.text.startswith("Найдорожче — Kyiv city: 109.64 грн/л")


def test_units_chain_keeps_valid_unit_and_resets_invalid():
    assert home.update_units("Milk", "L") == (["KG", "L"], "L")
    assert home.update_units("Sugar", "L") == (["KG"], "KG")


def test_save_selection():
    assert home.save_selection("L", 3, "Milk", [2014, 2017]) == {
        "commodity": "Milk", "unit": "L", "years": [2014, 2017]}
    with pytest.raises(PreventUpdate):
        home.save_selection(None, 1, "Milk", [2014, 2017])


def test_kpi_cards_values():
    cards = home.update_kpis(SELECTION)
    values = [card.children[1].children for card in cards]
    assert values == ["55.82 грн", "+19.6%", "Khmelnytskiy", "22"]


def test_kpi_cards_without_data():
    cards = home.update_kpis({"commodity": "Sugar", "unit": "KG", "years": [2030, 2031]})
    assert cards[0].children[0].children == "Немає даних"


def test_tabs_switch_figure():
    trend = home.update_graph("trend", SELECTION)
    markets = home.update_graph("markets", SELECTION)
    assert trend.layout.title.text.startswith("Хліб (борошно 1 ґатунку): медіана 55.82")
    assert markets.layout.title.text.startswith("Найдорожче — Khmelnytskiy: 73.35")


def test_rate_page():
    fig, note = kurs.update_rate(SELECTION)
    assert "Спільних місяців цін і курсу: 86" in note
    assert fig.layout.title.text.startswith("Ціна «Хліб (борошно 1 ґатунку)» з 12.2018")


def test_three_pages_registered():
    import dash
    assert [p["path"] for p in dash.page_registry.values()] == ["/", "/kurs", "/map"]
