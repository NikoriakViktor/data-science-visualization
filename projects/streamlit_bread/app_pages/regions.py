# app_pages/regions.py — головна відповідь Марті Петрівні: куди везти першими
import streamlit as st

from app_data import current_selection
from bread_data import kpis, missing_oblasts, num
from charts import change_chart

sel = current_selection()
k = kpis(sel["table"])
first, last = sel["years"]

col1, col2, col3 = st.columns(3)
col1.metric(f"Середня ціна, {last}", f"{num(k['price_last'], 2)} грн/{sel['unit']}",
            f"{num(k['change_pct'], sign=True)}% до {first}", delta_color="inverse",
            border=True)
col2.metric("Найбільше зростання", k["leader"], f"{num(k['leader_pct'], sign=True)}%",
            delta_color="inverse", border=True)
col3.metric("Областей у порівнянні", k["oblasts"],
            help="Лише області, де є ціни і за перший, і за останній рік періоду.",
            border=True)

bars = change_chart(sel["table"], sel["years"])
st.plotly_chart(bars, alt=bars.layout.title.text)
if missing := missing_oblasts(sel["filtered"], sel["table"]):
    st.caption("Без даних за обидва роки, тому не в порівнянні: " + ", ".join(missing) + ".")
