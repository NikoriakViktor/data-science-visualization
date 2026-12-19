# app_pages/table.py — таблиця для звіту і CSV
import streamlit as st

from app_data import current_selection
from bread_data import csv_name

sel = current_selection()
table, unit = sel["table"], sel["unit"]
first, last = sel["years"]

st.dataframe(
    table,
    hide_index=True,
    column_config={
        "oblast": st.column_config.TextColumn("Область"),
        "price_first": st.column_config.NumberColumn(f"{first}, грн/{unit}", format="%.2f"),
        "price_last": st.column_config.NumberColumn(f"{last}, грн/{unit}", format="%.2f"),
        "change_pct": st.column_config.ProgressColumn(
            "Зміна, %", format="%.1f%%", min_value=0.0,
            max_value=float(max(table["change_pct"].max(), 1.0)),
        ),
    },
    alt="Зміна ціни за областями",
)
st.download_button(
    "Завантажити CSV",
    data=table.round(2).to_csv(index=False).encode("utf-8-sig"),
    file_name=csv_name(sel["commodity"], sel["years"]),
    mime="text/csv",
    icon=":material/download:",
)
