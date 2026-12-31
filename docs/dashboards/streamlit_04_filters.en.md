# Streamlit sidebar filters

Lesson 4/13 · [Setup](streamlit.md#setup) · [Project files](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

From the project directory run `streamlit run step_04_filters.py`.

## Step 4. Filters in the sidebar { #step-4 }

“If Marta selects no regions, I’ll show an empty table.”

Anna turned a blank order form towards her.

“I want to see all of Ukraine. Do I have to write down every region?”

Solomiia opened the list and stopped.

“Yesterday I left it blank because I wanted all the prices. How do I tell ‘no selection’ from ‘no matches’?”

“Start with the whole stack of papers. When would you begin setting sheets aside?”

“As soon as there’s a name on the list. If nothing remains then, I’ll say which search found no data.”

“That makes the region an **optional filter**.”

Solomiia added a note under the field. “Leave blank to see all regions.”

Marta Petrivna asks: "Can I look at oil myself, without you?" Anna turns this into the language of code: "What must a widget return so that an ordinary pandas function, which knows nothing about Streamlit, can keep working?" From step 2 she already knows: a widget returns just a value.

Marta Petrivna wants to choose the product, regions and years herself. Widgets inside `with st.sidebar:` go into the side panel; each one returns a value that we pass on to an ordinary pandas function.

```python
# step_04_filters.py — filters in the sidebar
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
```

The labels: `Фільтри` = Filters, `Товар` = Product, `Області` = Regions, `усі області` = all regions, `Період` = Period. The last message counts the rows.

Three details worth noticing:

- `format_func=COMMODITY_UA.get`: the list shows `Хліб із борошна першого ґатунку` ("Bread made of first grade flour"), but the widget returns the key `"Bread (first grade flour)"`, which we use to filter the data.
- An empty `st.multiselect` means "all regions": that is the agreement in `filter_prices`. 24 regions selected by default would take half of the panel.
- A tuple `(2021, 2025)` as the value turns the slider into a range: it returns two years.

The filtering itself is in `bread_data.py`:

```python
# bread_data.py (fragment)
def filter_prices(
    prices: pd.DataFrame,
    commodity: str,
    oblasts: list[str],
    years: tuple[int, int],
) -> pd.DataFrame:
    """Rows of one product for the years; an empty list of regions means all regions."""
    mask = (prices["commodity"] == commodity) & prices["year"].between(*years)
    if oblasts:
        mask &= prices["oblast"].isin(oblasts)
    return prices[mask]
```

![Step 4: filters in the sidebar, 1,348 rows of first grade bread for 2021–2025](img/st_04_filters.png)

What each widget returns and what traps they have is in the reference page, section ["Input widgets"](../reference/streamlit.md#widgets).

---

---

**Try it yourself.** Select oil and one region. Distinguish a year with no records from a zero price in the filtered table.

← [3. How st.cache_data works in Streamlit](streamlit_03_cache.md) · [5. Streamlit KPI cards and price changes with st.metric](streamlit_05_kpi.md) →
