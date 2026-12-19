# step_09_state.py — стан: значення фільтрів у st.session_state і кнопка «Скинути»
import streamlit as st

from bread_data import (COMMODITY_UA, change_by_oblast, csv_name, filter_prices, kpis,
                        missing_oblasts, monthly_by_oblast, monthly_mean, num, read_prices,
                        unit_of)
from charts import change_chart, trend_chart

st.set_page_config(page_title="Хліб по областях", page_icon=":material/bakery_dining:",
                   layout="wide")


@st.cache_data(show_spinner="Читаю ціни WFP…")
def load_prices():
    return read_prices()


DEFAULTS = {"commodity": "Bread (first grade flour)", "oblasts": [], "years": (2021, 2025)}
for name, value in DEFAULTS.items():
    st.session_state.setdefault(name, value)


def reset_filters():
    """Колбек кнопки: виконується ДО перезапуску, тож віджети ще не створені."""
    for name, value in DEFAULTS.items():
        st.session_state[name] = value


prices = load_prices()

with st.sidebar:
    st.header("Фільтри")
    commodity = st.selectbox("Товар", list(COMMODITY_UA), format_func=COMMODITY_UA.get,
                             key="commodity")
    oblasts = st.multiselect("Області", sorted(prices["oblast"].unique()),
                             placeholder="усі області", key="oblasts")
    years = st.slider("Період", 2019, 2026, key="years")
    st.button("Скинути фільтри", icon=":material/restart_alt:", on_click=reset_filters,
              width="stretch")

filtered = filter_prices(prices, commodity, oblasts, years)
table = change_by_oblast(filtered, years)
unit = unit_of(prices, commodity)

st.title("Хліб по областях")
st.caption(f"{COMMODITY_UA[commodity]}, середня ціна за рік, {years[0]} → {years[1]}")

if table.empty:
    st.warning("Оберіть період щонайменше з двох років і області, де є ціни за обидва роки.",
               title="Нема з чим порівняти")
    st.stop()

k = kpis(table)
col1, col2, col3 = st.columns(3)
col1.metric(f"Середня ціна, {years[1]}", f"{num(k['price_last'], 2)} грн/{unit}",
            f"{num(k['change_pct'], sign=True)}% до {years[0]}", delta_color="inverse",
            border=True)
col2.metric("Найбільше зростання", k["leader"], f"{num(k['leader_pct'], sign=True)}%",
            delta_color="inverse", border=True)
col3.metric("Областей у порівнянні", k["oblasts"],
            help="Лише області, де є ціни і за перший, і за останній рік періоду.",
            border=True)

tab_regions, tab_trend, tab_table = st.tabs(["Області", "Динаміка", "Таблиця"])

with tab_regions:
    bars = change_chart(table, years)
    st.plotly_chart(bars, alt=bars.layout.title.text)
    if missing := missing_oblasts(filtered, table):
        st.caption("Без даних за обидва роки, тому не в порівнянні: " + ", ".join(missing) + ".")

with tab_trend:
    trend = trend_chart(monthly_by_oblast(filtered), monthly_mean(filtered), unit)
    st.plotly_chart(trend, alt=trend.layout.title.text)

with tab_table:
    left, right = st.columns([3, 1])
    with left:
        st.dataframe(
            table,
            hide_index=True,
            column_config={
                "oblast": st.column_config.TextColumn("Область"),
                "price_first": st.column_config.NumberColumn(f"{years[0]}, грн/{unit}",
                                                             format="%.2f"),
                "price_last": st.column_config.NumberColumn(f"{years[1]}, грн/{unit}",
                                                            format="%.2f"),
                "change_pct": st.column_config.ProgressColumn(
                    "Зміна, %", format="%.1f%%", min_value=0.0,
                    max_value=float(max(table["change_pct"].max(), 1.0)),
                ),
            },
            alt="Зміна ціни за областями",
        )
    with right:
        st.download_button(
            "Завантажити CSV",
            data=table.round(2).to_csv(index=False).encode("utf-8-sig"),
            file_name=csv_name(commodity, years),
            mime="text/csv",
            icon=":material/download:",
            width="stretch",
        )
        st.caption("Файл відкривається в Excel з кирилицею: кодування UTF-8 з BOM.")
