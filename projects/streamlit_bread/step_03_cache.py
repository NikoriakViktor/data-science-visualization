# step_03_cache.py — дані читаються один раз: st.cache_data
import streamlit as st

from bread_data import read_prices


@st.cache_data(show_spinner="Читаю ціни WFP…")
def load_prices():
    print("  load_prices(): читаю CSV з диска")
    return read_prices()


print("▶ скрипт стартував")
prices = load_prices()

st.title("Хліб по областях")
st.write(f"Рядків: **{len(prices)}**, областей: **{prices['oblast'].nunique()}**, "
         f"період: {prices['date'].min():%m.%Y}–{prices['date'].max():%m.%Y}.")
st.dataframe(prices.head(10), hide_index=True)
