# Streamlit tables and CSV downloads

Lesson 7/13 · [Setup](streamlit.md#setup) · [Project files](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

From the project directory run `streamlit run step_07_table.py`.

## Step 7. A table and a CSV download { #step-7 }

“I’ll send exactly what Marta sees,” Solomiia promised.

A minute later Taras asked why his table had three regions when the email mentioned two.

“I took the third one off the screen. I’ve even got a screenshot. Where did I get the file from?”

Anna laid the original register beside a two-row extract.

“Which sheet went into the copier?”

“The original… I should select the rows once and use those rows for both the table and the file.”

“Turning those rows into CSV text is called **serialization**.”

Solomiia opened the download in a text editor. Two regions this time. The column headings surprised her.

Marta Petrivna asks: "And how do I send these numbers to the donors? They will not open a screenshot in Excel."

Marta Petrivna forwards the numbers to the donors, so under the charts there is a table that can be downloaded. `column_config` sets readable column names, number formats and a progress bar instead of a bare percentage.

🤔 **Predict first:** on the screen a column is called `Область` ("Oblast", region). What will be in the first line of the downloaded CSV?

1. `Область,2021, грн/кг,2025, грн/кг,Зміна, %`, like on the screen.
2. `oblast,price_first,price_last,change_pct`, like in the DataFrame.

What is new compared with step 6:

```python
# step_07_table.py — a table with column_config and a CSV download
# ...
st.subheader("Таблиця для звіту")
st.dataframe(
    table,
    hide_index=True,
    column_config={
        "oblast": st.column_config.TextColumn("Область"),
        "price_first": st.column_config.NumberColumn(f"{years[0]}, грн/{unit}", format="%.2f"),
        "price_last": st.column_config.NumberColumn(f"{years[1]}, грн/{unit}", format="%.2f"),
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
    file_name=csv_name(commodity, years),
    mime="text/csv",
    icon=":material/download:",
)
```

The texts: `Таблиця для звіту` = Table for the report, `Зміна, %` = Change, %, `Завантажити CSV` = Download CSV.

![Step 7: a table with the column names "Область", "2021, грн/кг", "2025, грн/кг", change bars and a "Завантажити CSV" button](img/st_07_table.png)

??? success "Check yourself"

    Option 2. The CSV is made by `table.to_csv(...)`, and `table` is the same DataFrame with the columns `oblast`, `price_first`, `price_last`, `change_pct`. `column_config` lives only in `st.dataframe` and knows nothing about the file. If the donors need other names, rename the columns with `table.rename(columns=...)` before `to_csv`.

- `column_config` changes only the **display**: in the DataFrame the columns stay `price_first`, `change_pct`, and these names go into the CSV.
- `encode("utf-8-sig")` adds a BOM mark at the start of the file. By it Excel recognises UTF-8 and shows the Cyrillic region names correctly.
- `csv_name("Bread (first grade flour)", (2021, 2025))` gives `bread_first_grade_flour_2021_2025.csv`, a name without spaces and brackets.

Tables, editing and row selection are in the reference page, section ["Data and charts"](../reference/streamlit.md#data); other ways to hand out a file are in the section ["Files: upload and download"](../reference/streamlit.md#files).

---

---

**Try it yourself.** Filter two regions and download a CSV with st.download_button. Compare its region names and row count with the displayed table.

← [6. Plotly charts in Streamlit](streamlit_06_charts.md) · [8. Streamlit layouts with tabs and columns](streamlit_08_layout.md) →
