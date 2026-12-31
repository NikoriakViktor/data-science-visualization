# Testing Dash data, callbacks and the interface

Lesson 11/12 · [Setup](dash.md#setup) · [Project files](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

From the project directory run `python -m pytest -q`.

## Step 11. Tests { #step-11 }

“The function returned the milk price. We can show it now.”

Anna opened the page. Milk was selected, but the chart title still said bread.

“How did I get the right answer and show Marta the wrong one?”

“Show me where your test clicked the menu.”

Solomiia traced the lines from top to bottom.

“Nowhere. I passed milk to the function myself. This time I’ll select it on the page and read the title.”

“That’s an **end-to-end test**. It follows the user’s path.”

“Then I’ll switch to litres and check that the axis changes too.”

Taras asks: "You just changed `data.py`. How do you know that the `Ціни і курс` page still shows 86 months? Do you open the browser and click again?" Anna asks herself: "And do I need a browser to check a callback?"

A callback is an ordinary Python function: the Dash decorator registers it, but you can call it directly with any arguments. So most tests need no browser and no server:

```python title="tests/test_callbacks.py"
"""Callbacks are ordinary functions: we call them directly, without a browser."""
import importlib
from pathlib import Path

import pytest
from dash.exceptions import PreventUpdate

import app as final_app  # noqa: F401  — creates Dash(use_pages=True) and registers the pages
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
```

`tests/conftest.py` adds the app folder to `sys.path`, and `tests/test_data.py` checks the data layer separately (finding `data/`, the cache, units, KPIs, the rate without doubled months).

One test is worth running in a **real browser**: it catches what Python cannot see: JavaScript errors, wrong `id`s, the chain of callbacks. Dash has a `dash_duo` fixture for this (the `dash[testing]` package): it starts a server, opens Chrome through Selenium and closes everything after the test.

```python title="tests/test_ui.py"
"""One browser test with dash_duo: a real server + Chrome.

You need `pip install "dash[testing]"` and Chrome with chromedriver in PATH.
Without chromedriver the test is skipped, and the other tests still run.
"""
import shutil

import pytest

pytestmark = pytest.mark.skipif(shutil.which("chromedriver") is None,
                                reason="chromedriver не знайдено в PATH")


def test_choose_milk_in_litres(dash_duo):
    from app import app

    dash_duo.start_server(app)
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "Хліб (борошно 1 ґатунку)", timeout=20)

    # the menu has 33 products: "Молоко" is below the visible part, so we search for it first
    dash_duo.find_element("#commodity").click()
    dash_duo.find_element(".dash-dropdown-search").send_keys("Молоко")
    dash_duo.find_element(".dash-dropdown-option").click()     # the only option after the search
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "Молоко", timeout=20)
    dash_duo.select_dcc_dropdown("#unit", value="L")
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "грн/л", timeout=20)

    dash_duo.find_element("#tabs .tab:nth-child(2)").click()   # "Markets now"
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "Найдорожче — Kirovohrad", timeout=20)
    assert dash_duo.get_logs() == []
```

The test picks milk (`Молоко`), switches the unit to `L`, opens the `Ринки зараз` tab and expects the title "The most expensive: Kirovohrad".

Run from the `projects/dash_bread` folder:

```bash
pip install pytest "dash[testing]"
pytest tests -q
```

Without `chromedriver` the browser test is skipped (`s`), and the rest pass:

```text
..................................s                                      [100%]
34 passed, 1 skipped
```

With Chrome and `chromedriver` in `PATH` (`--headless` means no browser window):

```bash
pytest tests -q --headless
```

If the browser test passes too, expect 35 passing tests. In `tests/test_markets.py`, inspect the checks for two Kyiv prices, an empty period and a change of unit.

!!! tip "`select_dcc_dropdown` and long menus"
    The helper `dash_duo.select_dcc_dropdown("#commodity", value="Молоко")` clicks an option in an open menu. In a menu of 33 products `Молоко` is below the visible part, and Selenium fails with `ElementClickInterceptedException: element click intercepted`. So the test first types the name into the menu search box (`.dash-dropdown-search`) and clicks the only option left.

---

**Try it yourself.** Test the calculation, callback and milk selection in the browser. Why can the function return the right result while the chart stays unchanged?

← [10. Dash Pages and a map of Ukraine with Dash Leaflet](dash_10_pages.md) · [12. Deploy Dash on Render and run it in Docker](dash_12_deploy.md) →
