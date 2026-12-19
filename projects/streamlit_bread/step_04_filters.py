# step_04_filters.py — фільтри в бічній панелі
import streamlit as st

from bread_data import COMMODITY_UA, filter_prices, read_prices


@st.cache_data(show_spinner="Читаю ціни WFP…")
def load_prices():
    return read_prices()


prices = load_prices()

with st.sidebar:
    st.header("Фільтри")
    commodity = st.selectbox("Товар", list(COMMODITY_UA), format_func=COMMODITY_UA.get)
    oblasts = st.multiselect("Області", sorted(prices["oblast"].unique()),
                             placeholder="усі області")
    years = st.slider("Період", 2019, 2026, (2021, 2025))

filtered = filter_prices(prices, commodity, oblasts, years)

st.title("Хліб по областях")
st.write(f"{COMMODITY_UA[commodity]}, {years[0]}–{years[1]}: **{len(filtered)}** рядків.")
st.dataframe(filtered.head(20), hide_index=True)
