# Тестування Streamlit із pytest і AppTest

Урок 12/13 · [Підготовка](streamlit.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

У папці проєкту виконай `python -m pytest -q`.

## Крок 12. Тести { #step-12 }

— Я вчора змінила `bread_data.py`, — сказала Соломія. — Зранку перевірила останню сторінку. Усе працює.

— А на четвертому кроці олію ще можна вибрати?

Соломія потяглася відкривати четвертий приклад і зупинилася.

— Анно, а можна один раз написати, куди натиснути і що я маю побачити, а потім нехай це перевіряє Python?

Два види тестів — за двома шарами застосунку:

- **логіка** (`bread_data.py`) — звичайний `pytest`, без Streamlit;
- **інтерфейс** — `streamlit.testing.v1.AppTest`: виконує скрипт без браузера й сервера, дає «натиснути» віджети і перевірити, що з'явилось.

```python
# tests/test_bread_data.py (фрагмент)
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
```

```python
# tests/test_app.py (фрагмент)
APP_DIR = Path(__file__).resolve().parents[1]
APP = str(APP_DIR / "streamlit_app.py")
STEPS = sorted(APP_DIR.glob("step_*.py"))


def run_app() -> AppTest:
    return AppTest.from_file(APP, default_timeout=30).run()


@pytest.mark.parametrize("step", STEPS, ids=[s.name for s in STEPS])
def test_every_step_runs(step):
    at = AppTest.from_file(str(step), default_timeout=30).run()
    assert not at.exception

# ...

def test_reset_button_restores_defaults():
    at = run_app()
    at.multiselect(key="oblasts").select("Львівська").run()
    at.slider(key="years").set_range(2019, 2026).run()
    assert at.session_state["oblasts"] == ["Львівська"]
    at.button[0].click().run()
    assert at.session_state["oblasts"] == []
    assert tuple(at.session_state["years"]) == (2021, 2025)
    assert not at.exception


@pytest.mark.parametrize("page", ["app_pages/trend.py", "app_pages/table.py"])
def test_other_pages_open(page):
    at = run_app()
    at.switch_page(page).run()
    assert not at.exception
```

- `at.multiselect(key="oblasts")` знаходить віджет за `key` — ще одна причина давати віджетам ключі.
- `.run()` після кожної дії — як перезапуск у браузері.
- `test_every_step_runs` запускає **кожен** файл кроку: якщо зміна в `bread_data.py` зламає крок 4, тест це покаже.
- `default_timeout=30`: за замовчуванням `AppTest` чекає 3 секунди, а перший імпорт Plotly на повільній машині буває довшим.

```bash
pip install pytest
pytest
```

```text
.......................                                                  [100%]
23 passed in 2.79s
```

`pytest.ini` у папці проєкту додає її в `sys.path` (`pythonpath = .`), тому тести імпортують `bread_data` без встановлення пакета. Більше про `AppTest` — у довіднику, розділ [«Тести»](../reference/streamlit.md#testing).

---

---

**Перевір самостійно.** Перевір обчислення зміни ціни та вибір товару в інтерфейсі. Який тест виявить, що після зміни фільтра картка показує старе число?

← [11. Тема Streamlit у config.toml](streamlit_11_theme.md) · [13. Публікація Streamlit у Community Cloud і Docker](streamlit_13_deploy.md) →
