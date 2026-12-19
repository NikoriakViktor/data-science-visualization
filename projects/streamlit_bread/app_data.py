"""Спільне для всіх сторінок: кешовані дані, фільтри за замовчуванням, поточний вибір.

Сторінки з app_pages/ виконуються у власному просторі імен і не бачать функцій
зі streamlit_app.py, тому все спільне живе тут.
"""

import streamlit as st

from bread_data import change_by_oblast, filter_prices, read_prices, unit_of

DEFAULTS = {"commodity": "Bread (first grade flour)", "oblasts": [], "years": (2021, 2025)}


@st.cache_data(show_spinner="Читаю ціни WFP…")
def load_prices():
    return read_prices()


def init_filters():
    """Записує значення за замовчуванням у session_state один раз за сесію."""
    for name, value in DEFAULTS.items():
        st.session_state.setdefault(name, value)


def reset_filters():
    """Колбек кнопки: виконується ДО перезапуску, тож віджети ще не створені."""
    for name, value in DEFAULTS.items():
        st.session_state[name] = value


def current_selection() -> dict:
    """Дані під поточні фільтри з session_state; зупиняє сторінку, якщо порівнювати нема з чим."""
    prices = load_prices()
    commodity = st.session_state["commodity"]
    years = st.session_state["years"]
    filtered = filter_prices(prices, commodity, st.session_state["oblasts"], years)
    table = change_by_oblast(filtered, years)
    if table.empty:
        st.warning("Оберіть період щонайменше з двох років і області, де є ціни за обидва роки.",
                   title="Нема з чим порівняти")
        st.stop()
    return {"commodity": commodity, "years": years, "filtered": filtered, "table": table,
            "unit": unit_of(prices, commodity)}
