# Streamlit layouts with tabs and columns

Lesson 8/13 · [Setup](streamlit.md#setup) · [Project files](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

From the project directory run `streamlit run step_08_layout.py`.

## Step 8. Layout: tabs and columns { #step-8 }

“Everything fits,” Solomiia said.

Taras turned his phone towards her. The first screen showed nothing but filters.

“Where’s the number I’m supposed to give the driver?”

“At the bottom… I don’t even know how many times you’ll have to scroll.”

Anna folded the printout into quarters.

“What if he only has time to unfold one part?”

“I’ll keep the three figures at the top. The chart and table can open separately.”

“That’s **visual hierarchy**. How will you test it?”

Solomiia handed Marta the phone and asked her to find the price change without opening the table.

The page has grown long: KPIs, two charts, a table. Marta Petrivna must see the main thing without scrolling. Anna leaves the KPIs at the top and puts the rest into tabs: the first is `Області` ("Regions"), because it answers "where to deliver".

🤔 **Predict first:** Marta Petrivna opened the page on the `Області` tab and does not look at `Динаміка` ("Trend"). How many Plotly charts does Python build on every rerun?

1. One: only the visible tab.
2. Two: both the bars and the line.

What is new compared with step 7:

```python
# step_08_layout.py — layout: KPIs on top, the rest in tabs
import streamlit as st

# ...
st.set_page_config(page_title="Хліб по областях", page_icon=":material/bakery_dining:",
                   layout="wide")

# ...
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
            # ... the same column_config as in step 7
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
```

The tabs are `Області` (Regions), `Динаміка` (Trend) and `Таблиця` (Table). The caption under the button says: "The file opens in Excel with Cyrillic letters: UTF-8 encoding with BOM."

![Step 8: a wide page, KPIs in a row and the tabs "Області · Динаміка · Таблиця"](img/st_08_tabs.png)

- `st.set_page_config(layout="wide")` makes the page as wide as the window and sets the name and icon of the browser tab. The `:material/...:` icons are Material Symbols.
- `st.columns([3, 1])` gives two columns with widths in the ratio 3 : 1.
- `width="stretch"` stretches the button to the full width of the column (by default buttons are narrow, the size of their text).

??? success "Check yourself"

    Option 2. `AppTest` for `step_08_layout.py` finds three tabs on the page and **two** `plotly_chart` elements, although only one tab is open. The `with tab_...:` blocks are ordinary code, and Python runs all of them; a tab only hides the result in the browser.

!!! tip "Tabs do not save computation"
    `st.tabs` only hides content: on every rerun Python runs the code of **all** tabs, and the browser gets both charts. Here this is cheap. If a tab holds something heavy (a database query, a model), move it to a separate page ([step 10](streamlit_10_pages.md#step-10)) or switch it on with `st.segmented_control` and an `if`.

All containers (`st.sidebar`, `st.columns`, `st.tabs`, `st.expander`, `st.container`) are in the reference page, section ["Layout: sidebar, columns, tabs"](../reference/streamlit.md#layout).

---

---

**Try it yourself.** Place key figures above the charts with st.columns. What answer will Marta see without switching tabs?

← [7. Streamlit tables and CSV downloads](streamlit_07_csv.md) · [9. Reset Streamlit filters with st.session_state](streamlit_09_state.md) →
