# Build a multipage Streamlit app

Lesson 10/13 · [Setup](streamlit.md#setup) · [Project files](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

From the project directory run `streamlit run streamlit_app.py`.

## Step 10. Several pages { #step-10 }

“I’ll copy the menu onto every page. That keeps them identical.”

Anna crossed out a year on the first copy.

“And now?”

“One page already has a different period. I’ll have to remember every place I changed it.”

Anna laid out two sheets and a ruler.

“How would you mark the same interval on both?”

“Use the same ruler. I’ll choose the years once before opening either page. Each gets the same bounds.”

“That’s **shared state across pages**.”

Solomiia moved the product selector to the shared menu too. To test it, she chose oil and switched to the table.

Anna looks through `step_09_state.py` and asks herself: "What here is needed by all tabs, and what only by one?" The filters and the data are needed by all, the charts each by its own tab. This is the line along which the file is cut into pages.

Tabs in one file are already crowded: `step_09_state.py` has grown to 104 lines. We split the final app into pages: `streamlit_app.py` is the entry point with filters and the menu, and each page is a separate file in `app_pages/`. The shared things (cache, filters, current selection) go into the `app_data.py` module, because pages run in their own namespace and do not see the functions from `streamlit_app.py`.

```python
# app_data.py
"""Shared by all pages: cached data, default filters, the current selection.

Pages from app_pages/ run in their own namespace and do not see the functions
from streamlit_app.py, so everything shared lives here.
"""

import streamlit as st

from bread_data import change_by_oblast, filter_prices, read_prices, unit_of

DEFAULTS = {"commodity": "Bread (first grade flour)", "oblasts": [], "years": (2021, 2025)}


@st.cache_data(show_spinner="Читаю ціни WFP…")
def load_prices():
    return read_prices()


def init_filters():
    """Writes the default values into session_state once per session."""
    for name, value in DEFAULTS.items():
        st.session_state.setdefault(name, value)


def reset_filters():
    """Button callback: runs BEFORE the rerun, so the widgets are not created yet."""
    for name, value in DEFAULTS.items():
        st.session_state[name] = value


def current_selection() -> dict:
    """Data for the current filters from session_state; stops the page if there is nothing to compare."""
    prices = load_prices()
    commodity = st.session_state["commodity"]
    years = st.session_state["years"]
    filtered = filter_prices(prices, commodity, st.session_state["oblasts"], years)
    table = change_by_oblast(filtered, years)
    if table.empty:
        st.warning("Оберіть період щонайменше з двох років і області, де є ціни за обидва роки.",
                   title="Нема з чим порівняти")
        st.stop()
    return {"commodity": commodity, "years": years, "filtered": filtered, "table": table,
            "unit": unit_of(prices, commodity)}
```

The entry point holds the filters in the sidebar (they are the same on all pages) and the menu at the top:

```python
# streamlit_app.py — the final app: filters for all pages + navigation
import streamlit as st

from app_data import init_filters, load_prices, reset_filters
from bread_data import COMMODITY_UA

st.set_page_config(page_title="Хліб по областях", page_icon=":material/bakery_dining:",
                   layout="wide")

init_filters()
prices = load_prices()

with st.sidebar:
    st.header("Фільтри")
    st.selectbox("Товар", list(COMMODITY_UA), format_func=COMMODITY_UA.get, key="commodity")
    st.multiselect("Області", sorted(prices["oblast"].unique()), placeholder="усі області",
                   key="oblasts")
    st.slider("Період", 2019, 2026, key="years")
    st.button("Скинути фільтри", icon=":material/restart_alt:", on_click=reset_filters,
              width="stretch")
    st.caption("Дані: WFP, регіональні ринки, 01.2019–08.2026. Рік 2026 — неповний.")

page = st.navigation(
    [
        st.Page("app_pages/regions.py", title="Куди везти", icon=":material/location_on:",
                help="Зміна ціни за областями за період: де товар подорожчав найбільше."),
        st.Page("app_pages/trend.py", title="Динаміка", icon=":material/show_chart:",
                help="Ціна по місяцях: сірі лінії — області, помаранчева — середня."),
        st.Page("app_pages/table.py", title="Таблиця", icon=":material/table_view:",
                help="Ціни за перший і останній рік періоду, зміна у % і CSV для звіту."),
    ],
    position="top",
)

st.title("Хліб по областях")
st.caption(f"{COMMODITY_UA[st.session_state['commodity']]}, "
           f"{st.session_state['years'][0]} → {st.session_state['years'][1]}")
page.run()
```

The menu has three pages: `Куди везти` (Where to deliver), `Динаміка` (Trend) and `Таблиця` (Table). Their `help` texts explain each one, and the sidebar caption says: "Data: WFP, regional markets, 01.2019–08.2026. The year 2026 is incomplete."

A page is an ordinary script without wrapper functions. For example, the trend page:

```python
# app_pages/trend.py — monthly price trend
import streamlit as st

from app_data import current_selection
from bread_data import monthly_by_oblast, monthly_mean
from charts import trend_chart

sel = current_selection()
trend = trend_chart(monthly_by_oblast(sel["filtered"]), monthly_mean(sel["filtered"]),
                    sel["unit"])
st.plotly_chart(trend, alt=trend.layout.title.text)
st.caption("Наведи на сіру лінію, щоб побачити область. Подвійний клік — повернути масштаб.")
```

The caption means "Hover over a grey line to see the region. Double click to restore the zoom."

`app_pages/regions.py` has the KPIs and bars from steps 5–6, `app_pages/table.py` the table and button from step 7; the full files are in the [repository](https://github.com/NikoriakViktor/streamlit-bread-dashboard/tree/main/app_pages).

```bash
streamlit run streamlit_app.py
```

![The "Динаміка" (Trend) page: the menu at the top, grey lines of the regions and the orange mean, the title "Середня ціна зросла з 22 до 48 грн/кг (×2,2)"](img/st_app_trend.png)

![The "Таблиця" (Table) page: prices for 2021 and 2025 by region, change bars and the CSV button](img/st_app_table.png)

- `st.navigation([...], position="top")` returns the chosen page, `page.run()` runs its file. The code before `page.run()` (filters, title) runs on **every** page.
- The filters are kept when you move between pages, because the entry point creates the widgets on every run, and their `key`s live in `st.session_state`.
- Page addresses come from the file names: `/trend`, `/table`; the first page is `/`.
- The folder is called `app_pages/`, not `pages/`: Streamlit scans a `pages/` folder by itself (the old way of multipage apps), and the two ways of navigation would conflict.

Another example of a multipage app and `st.query_params` is in the reference page, section ["Several pages"](../reference/streamlit.md#pages).

---

---

**Try it yourself.** Choose a product on the regions page and open the table. Where should the selection live so that every page shows the same product?

← [9. Reset Streamlit filters with st.session_state](streamlit_09_state.md) · [11. Set a Streamlit theme in config.toml](streamlit_11_theme.md) →
