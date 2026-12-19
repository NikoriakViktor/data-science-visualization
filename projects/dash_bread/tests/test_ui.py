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
