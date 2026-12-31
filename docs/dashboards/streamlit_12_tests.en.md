# Test Streamlit with pytest and AppTest

Lesson 12/13 · [Setup](streamlit.md#setup) · [Project files](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

From the project directory run `python -m pytest -q`.

## Step 12. Tests { #step-12 }

“I changed `bread_data.py` yesterday,” Solomiia said. “I checked the last page this morning. Everything works.”

“Can I still choose oil in step four?”

Solomiia reached to open the fourth example and stopped.

“Anna, could I write down what to click and what I expect to see just once, then have Python check it for me?”

Two kinds of tests, for the two layers of the app:

- the **logic** (`bread_data.py`): ordinary `pytest`, without Streamlit;
- the **interface**: `streamlit.testing.v1.AppTest` runs the script without a browser or server, lets you "press" widgets and check what appeared.

```python
# tests/test_bread_data.py (fragment)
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
# tests/test_app.py (fragment)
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

- `at.multiselect(key="oblasts")` finds a widget by its `key`: one more reason to give widgets keys.
- `.run()` after each action is like a rerun in the browser.
- `test_every_step_runs` runs **every** step file: if a change in `bread_data.py` breaks step 4, the test shows it.
- `default_timeout=30`: by default `AppTest` waits 3 seconds, and the first import of Plotly on a slow machine can take longer.

```bash
pip install pytest
pytest
```

```text
.......................                                                  [100%]
23 passed in 2.79s
```

`pytest.ini` in the project folder adds it to `sys.path` (`pythonpath = .`), so the tests import `bread_data` without installing a package. More about `AppTest` is in the reference page, section ["Tests: `AppTest`"](../reference/streamlit.md#testing).

---

---

**Try it yourself.** Test the price calculation and the product selector. Which test catches a card that still shows the previous value after a filter change?

← [11. Set a Streamlit theme in config.toml](streamlit_11_theme.md) · [13. Deploy Streamlit with Community Cloud and Docker](streamlit_13_deploy.md) →
