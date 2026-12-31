# Тести Dash для даних, callbacks та інтерфейсу

Урок 11/12 · [Підготовка](dash.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

У папці проєкту виконай `python -m pytest -q`.

## Крок 11. Тести { #step-11 }

— Функція повернула ціну молока. Можна показувати.

Анна відкрила сторінку. У меню було молоко, у заголовку графіка залишився хліб.

— Як я примудрилася отримати правильну відповідь і показати Марті неправильну?

— Покажи, де у твоєму тесті ти натиснула на меню.

Соломія провела пальцем від першого рядка до останнього.

— Ніде. Я сама передала молоко у функцію. А тепер виберу його на сторінці й прочитаю заголовок.

— Це **наскрізний тест**. Він проходить той самий шлях, що й користувач.

— Тоді ще перемкну одиницю на літри. Перевірю, що вона змінилася й на осі.

Тарас питає: «Ти щойно змінила `data.py`. Як ти знаєш, що сторінка "Ціни і курс" досі показує 86 місяців, — знову відкриваєш браузер і клацаєш?» Анна питає себе: «А чи потрібен браузер, щоб перевірити callback?»

Callback — звичайна Python-функція: декоратор Dash реєструє її, але викликати її можна напряму, з будь-якими аргументами. Тому більшість тестів — без браузера й сервера:

```python title="tests/test_callbacks.py"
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
```

`tests/conftest.py` додає теку застосунку в `sys.path`, а `tests/test_data.py` перевіряє шар даних окремо (пошук `data/`, кеш, одиниці, KPI, курс без подвійних місяців).

Один тест варто прогнати в **справжньому браузері** — він ловить те, чого не видно з Python: помилки JavaScript, неправильні `id`, ланцюжок callbacks. Для цього Dash має фікстуру `dash_duo` (пакет `dash[testing]`): вона запускає сервер, відкриває Chrome через Selenium і закриває все після тесту.

```python title="tests/test_ui.py"
"""Один браузерний тест через dash_duo: справжній сервер + Chrome.

Потрібні `pip install "dash[testing]"` і Chrome з chromedriver у PATH.
Без chromedriver тест пропускається, а решта тестів працює.
"""
import shutil

import pytest

pytestmark = pytest.mark.skipif(shutil.which("chromedriver") is None,
                                reason="chromedriver не знайдено в PATH")


def test_choose_milk_in_litres(dash_duo):
    from app import app

    dash_duo.start_server(app)
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "Хліб (борошно 1 ґатунку)", timeout=20)

    # у меню 33 товари: «Молоко» нижче видимої частини, тож спершу шукаємо його пошуком
    dash_duo.find_element("#commodity").click()
    dash_duo.find_element(".dash-dropdown-search").send_keys("Молоко")
    dash_duo.find_element(".dash-dropdown-option").click()     # єдиний варіант після пошуку
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "Молоко", timeout=20)
    dash_duo.select_dcc_dropdown("#unit", value="L")
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "грн/л", timeout=20)

    dash_duo.find_element("#tabs .tab:nth-child(2)").click()   # «Ринки зараз»
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "Найдорожче — Kirovohrad", timeout=20)
    assert dash_duo.get_logs() == []
```

Запуск з теки `projects/dash_bread`:

```bash
pip install pytest "dash[testing]"
pytest tests -q
```

Без `chromedriver` браузерний тест пропускається (`s`), решта проходять:

```text
..................................s                                      [100%]
34 passed, 1 skipped
```

З Chrome і `chromedriver` у `PATH` (`--headless` — без вікна браузера):

```bash
pytest tests -q --headless
```

Якщо браузерний тест теж пройде, буде 35 успішних тестів. У `tests/test_markets.py` перевір окремо дві київські ціни, порожній період і зміну одиниці.

!!! tip "`select_dcc_dropdown` і довгі меню"
    Помічник `dash_duo.select_dcc_dropdown("#commodity", value="Молоко")` клікає варіант у розкритому меню. У меню з 33 товарів «Молоко» нижче видимої частини, і Selenium падає з `ElementClickInterceptedException: element click intercepted`. Тому тест спершу вводить назву в поле пошуку меню (`.dash-dropdown-search`) і клікає єдиний варіант, що лишився.

---

**Перевір самостійно.** Перевір розрахунок, виклик функції та вибір молока у браузері. Чому правильний результат функції ще не гарантує оновлення графіка?

← [10. Dash Pages і карта України з Dash Leaflet](dash_10_pages.md) · [12. Публікація Dash на Render і запуск у Docker](dash_12_deploy.md) →
