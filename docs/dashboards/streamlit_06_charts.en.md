# Plotly charts in Streamlit

Lesson 6/13 · [Setup](streamlit.md#setup) · [Project files](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

From the project directory run `streamlit run step_06_charts.py`.

## Step 6. Plotly charts { #step-6 }

“I wrote ‘Where bread prices rose the most’.”

“What if Marta chooses oil?”

Solomiia went back to the filter. She changed the product, then the years. Now she had a simple test for each chart. Take a screenshot without the sidebar. Can you tell what’s being compared, over what period and in what units?

Two answers to two questions: "how did the price move" (a line) and "where is the largest growth" (bars). The charts are in `charts.py`, in the book's style: grey context, one accent colour, and **the title is a conclusion**, not a description.

```python
# charts.py
"""Plotly charts for the dashboard: grey context and one accent colour, as in the book."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

ACCENT = "#d46b2b"  # the "bread" orange from the Matplotlib chapter, a bit darker: contrast 3.5 : 1 with white
GREY = "#c8c8c8"


def _clean(fig: go.Figure) -> go.Figure:
    """Removes the extras: legend, x grid, wide margins."""
    fig.update_layout(
        showlegend=False,
        margin=dict(l=10, r=10, t=60, b=10),
        plot_bgcolor="white",
        title_font_size=16,
    )
    fig.update_xaxes(showgrid=False, title=None)
    fig.update_yaxes(gridcolor="#eeeeee")
    return fig


def trend_chart(by_oblast: pd.DataFrame, mean: pd.DataFrame, unit: str) -> go.Figure:
    """Grey lines of the regions and an orange mean: you see both the general movement and the spread."""
    start, end = mean["price"].iloc[0], mean["price"].iloc[-1]
    verb = "зросла" if end >= start else "знизилась"
    title = (
        f"Середня ціна {verb} з {start:.0f} до {end:.0f} грн/{unit} "
        f"(×{end / start:.1f})".replace(".", ",")
    )
    fig = px.line(by_oblast, x="date", y="price", line_group="oblast", title=title,
                  hover_name="oblast", labels={"price": f"грн/{unit}", "date": ""})
    fig.update_traces(line=dict(color=GREY, width=1))
    fig.add_scatter(x=mean["date"], y=mean["price"], mode="lines", name="середня",
                    line=dict(color=ACCENT, width=3), hovertemplate="%{y:.2f} грн")
    return _clean(fig)


def change_chart(table: pd.DataFrame, years: tuple[int, int], top: int = 3) -> go.Figure:
    """Price change by region: the first top regions in the accent colour, the rest in grey."""
    leader = table.iloc[0]
    lead = "Найшвидше дорожчало" if leader["change_pct"] > 0 else "Скрізь подешевшало, найменше"
    title = (
        f"{lead} — {leader['oblast']}: "
        f"{leader['change_pct']:+.1f}% за {years[0]}–{years[1]}".replace(".", ",")
    )
    colors = [ACCENT if i < top else GREY for i in range(len(table))]
    fig = px.bar(table, x="change_pct", y="oblast", orientation="h", title=title,
                 labels={"change_pct": "зміна, %", "oblast": ""},
                 custom_data=["price_first", "price_last"])
    fig.update_traces(
        marker_color=colors,
        texttemplate="%{x:+.0f}%",
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}: %{x:.1f}%<br>%{customdata[0]:.2f} → %{customdata[1]:.2f} грн",
    )
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(height=max(300, 24 * len(table) + 100))
    return _clean(fig)
```

The titles are built from Ukrainian templates: the first says "The average price rose (or fell) from X to Y UAH/unit (×N)", the second "Fastest rise in …" or, if everything became cheaper, "Everything became cheaper, the smallest drop in …".

The titles are computed from the data: choose oil, and the title itself says where its growth is the largest. The accent goes to the three leaders, because Marta Petrivna needs several directions for the truck, not one.

What is new compared with step 5: two calls of `st.plotly_chart` and a caption about regions without data.

```python
# step_06_charts.py — Plotly charts: price trend and regions
# ...
trend = trend_chart(monthly_by_oblast(filtered), monthly_mean(filtered), unit)
st.plotly_chart(trend, alt=trend.layout.title.text)

bars = change_chart(table, years)
st.plotly_chart(bars, alt=bars.layout.title.text)
if missing := missing_oblasts(filtered, table):
    st.caption("Без даних за обидва роки, тому не в порівнянні: " + ", ".join(missing) + ".")
```

The caption means "No data for both years, so not in the comparison: …".

![Step 6: the line "Середня ціна зросла з 22 до 48 грн/кг (×2,2)" (the average price rose from 22 to 48 UAH/kg) and bars with the three leaders in orange](img/st_06_charts.png)

- `st.plotly_chart` draws an ordinary Plotly figure from chapter 3, with hover tooltips, zoom and saving as PNG. By default it takes the full width of the column.
- `alt=` is the name of the chart for a screen reader. We pass the same conclusion title.
- The line compares **months** (January 2021 → December 2025), and the KPI compares **yearly averages**. So "×2.2" on the line and "+93.6%" on the card are different numbers, and both are correct.

Other ways of drawing (the built-in `st.line_chart`, Matplotlib, Altair) are in the reference page, section ["Data and charts"](../reference/streamlit.md#data).

---

---

**Try it yourself.** Switch from bread to oil. Check that the product name, unit and hover label on the Plotly chart change with the data.

← [5. Streamlit KPI cards and price changes with st.metric](streamlit_05_kpi.md) · [7. Streamlit tables and CSV downloads](streamlit_07_csv.md) →
