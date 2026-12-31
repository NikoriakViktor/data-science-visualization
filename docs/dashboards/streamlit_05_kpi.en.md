# Streamlit KPI cards and price changes with st.metric

Lesson 5/13 · [Setup](streamlit.md#setup) · [Project files](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

From the project directory run `streamlit run step_05_kpi.py`.

## Step 5. KPI: three numbers on cards { #step-5 }

Anna remembered the request from that morning.

“Mind if I record a minute for Maksym?”

“What should I say?” Taras sat up straight.

“He just wanted to hear us work.”

All three fell silent. Anna was the first to laugh.

“I’ve got 1,348 rows here,” Solomiia finally said. “What do I keep at the top?”

“How much time does Marta Petrivna have?”

“A minute. I’d put the average price of bread and the percentage change on the first card. On the second, the region with the biggest increase.”

“And the third card?”

The kettle began to rumble. Solomiia scrolled through the table. Anna opened her mouth to give her a hint, then picked up her cup instead.

“How many regions we could compare,” Solomiia said at last. “I’m looking at two years and the row counts are different.”

The phone read one minute and seven seconds. Anna sent the whole recording.

**The naive attempt.** The first thing that comes to mind is the average bread price over all regions for 2021 and for 2025, and their ratio. Anna does exactly that, and Taras asks at once: "Wait, do you have as many regions for 2025 as for 2021?" No: for 2021 there are prices from 24 regions, for 2025 from 21 (Donetsk, Luhansk and Odesa oblasts drop out). Here is what this does to the answer (mean of the regional means, first grade bread):

| Period | Mean over all regions present in each year | Only regions with both years |
|---|---|---|
| 2021 → 2025 | +94.1% (24 and 21 regions) | +93.6% (21 regions) |
| 2019 → 2025 | +141.4% (24 and 21 regions) | +137.7% (21 regions) |

For 2021 → 2025 the difference is half a percentage point, for 2019 → 2025 it is already 3.7. The prices are the same, only the set of regions changed. Marta Petrivna, moving the slider, would see a "jump" that never happened at the markets. That is why the functions below compare only regions that have both years. First, the functions in `bread_data.py`:

```python
# bread_data.py (fragment)
def change_by_oblast(filtered: pd.DataFrame, years: tuple[int, int]) -> pd.DataFrame:
    """Average price in the first and last year of the period and the change in %, largest first.

    A region with no data for one of the two years drops out of the comparison.
    """
    first, last = years
    empty = pd.DataFrame(columns=["oblast", "price_first", "price_last", "change_pct"])
    if first >= last:
        return empty  # one year: there is nothing to compare
    yearly = filtered.pivot_table(
        index="oblast", columns="year", values="price", aggfunc="mean"
    )
    if first not in yearly.columns or last not in yearly.columns:
        return empty
    table = (
        yearly[[first, last]]
        .dropna()
        .set_axis(["price_first", "price_last"], axis=1)
        .assign(change_pct=lambda d: (d["price_last"] / d["price_first"] - 1) * 100)
        .sort_values("change_pct", ascending=False)
        .reset_index()
    )
    return table


# ...

def kpis(table: pd.DataFrame) -> dict:
    """Numbers for the KPI row from the change_by_oblast table.

    We count only regions that have both years: otherwise the mean would "jump"
    when an expensive or cheap region leaves the sample, although prices did not change.
    """
    if table.empty:
        return {"price_first": None, "price_last": None, "change_pct": None,
                "leader": None, "leader_pct": None, "oblasts": 0}
    price_first = table["price_first"].mean()
    price_last = table["price_last"].mean()
    return {
        "price_first": price_first,
        "price_last": price_last,
        "change_pct": (price_last / price_first - 1) * 100,
        "leader": table["oblast"].iloc[0],
        "leader_pct": table["change_pct"].iloc[0],
        "oblasts": len(table),
    }
```

This is the same `pivot_table` as in the task ["Try it yourself"](../intro_pandas.md#practice) in the pandas part: the average price per year in each region, the change in percent, sorting. Now its result becomes cards.

What is new compared with step 4 (the full file is `step_05_kpi.py`):

```python
# step_05_kpi.py — the KPI row: st.metric with a delta
# ...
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
```

The cards are labelled `Середня ціна` (Average price), `Найбільше зростання` (Largest growth) and `Областей у порівнянні` (Regions in the comparison). The warning says: "Choose a period of at least two years and regions that have prices for both years", with the title "Nothing to compare".

![Step 5: KPIs — 45.08 UAH/kg (+93.6% since 2021), largest growth — Kherson oblast (+149.7%), 21 regions in the comparison](img/st_05_kpi.png)

- **`delta_color="inverse"`.** By default `st.metric` paints growth green, "good". For the price of bread growth is bad news, so we flip the colours: an arrow pointing up becomes red.
- **The delta is a string** `"+93,6% до 2021"` ("+93.6% since 2021"). Streamlit decides the arrow and colour by the first character: `-` means down, anything else means up. The function `num(..., sign=True)` adds the sign and writes a comma instead of a point.
- **`st.stop()`** stops the script: if there is nothing to compare (a period of one year), the user sees an explanation instead of a `KeyError` or empty cards.
- **The mean is only over the 21 regions with both years.** If we computed the 2021 mean over 24 regions and the 2025 mean over 21, the change would depend on which regions disappeared from the data, not on prices.

---

## One minute and seven seconds { #one-minute }

That evening Anna got a reply.

> **Maksym**<br>
> You held out a long time.

> **Anna**<br>
> I didn’t give her a hint in the end.

> **Maksym**<br>
> I know. I nearly blurted it out for you.

Anna smiled. “Typing…” appeared again, then vanished. A minute later another message came through.

> **Maksym**<br>
> Anna, when the kettle boiled, I forgot where I was for a second.

Anna played the recording again. She could hear herself setting the cup down on the table.

> **Anna**<br>
> Want me to record another one tomorrow?

> **Maksym**<br>
> Yes. I’ll have my tea with you.

Anna had just put her phone down when another line came in from the front.

> **Maksym**
>
> Just sit a little closer to the phone. I can hear everyone else. I can barely hear you.

Anna moved her cup to the place where she used to set his. Her phone was lying there by the socket.

---

**Try it yourself.** Change the starting year. Use two prices to check which amount belongs in the denominator when calculating percentage change.

← [4. Streamlit sidebar filters](streamlit_04_filters.md) · [6. Plotly charts in Streamlit](streamlit_06_charts.md) →
