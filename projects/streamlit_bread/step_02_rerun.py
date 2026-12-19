# step_02_rerun.py — модель перезапуску: кожна дія виконує файл від першого рядка
import time

import streamlit as st

from bread_data import num, read_prices

started = time.perf_counter()
prices = read_prices()  # без кешу: читаємо CSV на кожному перезапуску
print(f"▶ скрипт стартував: read_prices() {time.perf_counter() - started:.2f} с, {len(prices)} рядків")

st.title("Хліб по областях")

year = st.slider("Рік", 2019, 2026, 2025)
print(f"  slider повернув {year}")

bread = prices[(prices["commodity"] == "Bread (first grade flour)") & (prices["year"] == year)]
st.write(f"Хліб першого ґатунку в {year} році: у середньому **{num(bread['price'].mean(), 2)} грн/кг**.")
