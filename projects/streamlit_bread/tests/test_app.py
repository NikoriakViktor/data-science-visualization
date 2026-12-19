"""Інтерфейс: AppTest запускає застосунок без браузера і сервера."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP_DIR = Path(__file__).resolve().parents[1]
APP = str(APP_DIR / "streamlit_app.py")
STEPS = sorted(APP_DIR.glob("step_*.py"))


def run_app() -> AppTest:
    return AppTest.from_file(APP, default_timeout=30).run()


@pytest.mark.parametrize("step", STEPS, ids=[s.name for s in STEPS])
def test_every_step_runs(step):
    at = AppTest.from_file(str(step), default_timeout=30).run()
    assert not at.exception


def test_first_page_answers_where_to_go():
    at = run_app()
    assert not at.exception
    assert [m.label for m in at.metric] == [
        "Середня ціна, 2025", "Найбільше зростання", "Областей у порівнянні"]
    assert at.metric[1].value == "Херсонська"
    assert at.metric[2].value == "21"


def test_filters_change_the_answer():
    at = run_app()
    at.selectbox(key="commodity").select("Oil (sunflower)").run()
    assert not at.exception
    assert at.metric[0].value.endswith("грн/л")


def test_one_year_period_shows_warning_not_error():
    at = run_app()
    at.slider(key="years").set_range(2025, 2025).run()
    assert not at.exception
    assert "щонайменше з двох років" in at.warning[0].value
    assert not at.metric  # st.stop() не дав намалювати KPI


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
