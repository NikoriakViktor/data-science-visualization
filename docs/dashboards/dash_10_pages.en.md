# Dash Pages and a map of Ukraine with Dash Leaflet

Lesson 10/12 · [Setup](dash.md#setup) · [Project files](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

From the project directory run `python app.py`.

## Step 10. Several pages { #step-10 }

Taras's question, "is it all the exchange rate?", deserves a screen of its own. Anna asks herself: "How do I compare a price in hryvnias per kilogram and an exchange rate in hryvnias per dollar, if they have different units and scales?" Hence the idea of the index below. Dash can do several pages out of the box: `Dash(__name__, use_pages=True)` imports all modules from the `pages/` folder, and each module registers itself with `dash.register_page`. The app becomes:

```python title="app.py"
"""The final "Bread Basket" dashboard: three pages, a shared product choice in dcc.Store.

Run for development:   python app.py              → http://127.0.0.1:8050
Run as on a server:    gunicorn app:server -b 0.0.0.0:8050
"""
import os

import dash
from dash import Dash, dcc, html

import data

# The data is read once, at import time, before the first request.
data.load_prices()
data.load_rates()

app = Dash(__name__, use_pages=True, title="Хлібний кошик · ціни")
server = app.server  # the Flask app: this is what gunicorn runs

app.layout = html.Div(
    className="page",
    children=[
        html.Header(
            className="header",
            children=[
                html.H1("Хлібний кошик · ціни в Україні"),
                html.Nav(
                    className="nav",
                    children=[dcc.Link(page["name"], href=page["relative_path"])
                              for page in dash.page_registry.values()],
                ),
            ],
        ),
        # The product choice lives here, outside the pages, so it survives switching between them.
        dcc.Store(
            id="selection",
            storage_type="session",
            data={"commodity": data.DEFAULT_COMMODITY, "unit": data.DEFAULT_UNIT,
                  "years": list(data.year_bounds())},
        ),
        dash.page_container,
        html.Footer("Дані: WFP через HDX, курс — FAO. Регіональні ринки, роздрібні ціни, грн.",
                    className="footer"),
    ],
)

if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", 8050)))
```

The title of the browser tab means "Bread Basket · prices", the header "Bread Basket: where to deliver bread", and the footer "Data: WFP via HDX, exchange rate from FAO. Regional markets, retail prices, UAH."

What matters here:

- `dash.page_container` is the place where Dash puts the layout of the current page;
- `dash.page_registry` is a dictionary of all pages; we build the `dcc.Link` menu from it (switching without a reload);
- `dcc.Store` lies in the **shared** layout, not on a page, so the product choice survives switching between pages; `storage_type="session"` also survives a reload of the browser tab;
- `server = app.server` is the Flask app for gunicorn (step 12).

The `Огляд` ("Overview") page is step 9 moved into a module. The differences: instead of `app.layout` there is a `layout` variable, instead of `@app.callback` there is `@callback` from `dash` (a page module has no `app` variable), and the product menu and the slider have `persistence=True`, so that after coming back from another page they show what Marta Petrivna chose:

```python title="pages/home.py: the beginning and the callbacks (full file in the repository)"
"""The "Overview" page: filters, KPI cards and two tabs, trend and markets."""
import dash
from dash import Input, Output, State, callback, dcc, html
from dash.exceptions import PreventUpdate

import components
import data
import figures

dash.register_page(__name__, path="/", name="Огляд", order=0)

FIRST_YEAR, LAST_YEAR = data.year_bounds()

# ... controls() and layout are as in step 9, + persistence=True on the product menu and the slider
# ... update_units, update_kpis, update_graph are as in step 9, only @callback instead of @app.callback


@callback(
    Output("selection", "data"),
    Input("unit", "value"),            # product → unit → Store: updates at once
    Input("show", "n_clicks"),         # years: with the button
    State("commodity", "value"),
    State("years", "value"),
    prevent_initial_call=True,
)
def save_selection(unit, n_clicks, commodity, years):
    if not commodity or not unit:
        raise PreventUpdate
    return {"commodity": commodity, "unit": unit, "years": years}
```

The second page is a chart of price and exchange rate. Not two axes, but an **index** (the first common month = 100) on one axis, as in the [worked example of the book](../intro_pandas.md#practice):

```python title="pages/kurs.py"
"""The "Prices and rate" page: the product chosen on "Overview" against the UAH/USD rate."""
import dash
from dash import Input, Output, callback, dcc, html

import data
import figures

dash.register_page(__name__, path="/kurs", name="Ціни і курс", order=1)

layout = html.Div([
    html.P(
        "Тарас каже: «Та це все курс долара!» Перевіряємо: ціна й курс зведені до індексу "
        "(перший спільний місяць = 100) на одній осі — без другої осі, яку легко «підкрутити».",
        className="lead",
    ),
    html.P(id="rate-note", className="note"),
    dcc.Graph(id="rate-graph", config={"displayModeBar": False}),
])


@callback(
    Output("rate-graph", "figure"),
    Output("rate-note", "children"),
    Input("selection", "data"),
)
def update_rate(selection):
    both = data.price_vs_rate(selection["commodity"], selection["unit"])
    note = (f"Товар: {data.label(selection['commodity'])}, {data.unit_label(selection['unit'])}. "
            f"Спільних місяців цін і курсу: {len(both)}. Змінити товар — на сторінці «Огляд».")
    return figures.rate_figure(both, selection["commodity"]), note
```

The text on the page says: "Taras says: 'It is all the dollar rate!' We check: price and rate are turned into an index (first common month = 100) on one axis, without a second axis that is easy to 'tune'." The note under it says which product is shown, how many months the price and rate share, and that you change the product on the `Огляд` page.

```python title="data.py: price and rate as indexes"
@lru_cache(maxsize=1)
def load_rates() -> pd.DataFrame:
    """UAH/USD rate by month (the FAO series "Local currency units per USD")."""
    rates = pd.read_csv(
        find_data_dir() / RATES_FILE,
        usecols=["StartDate", "Element", "Months", "Value"],
        parse_dates=["StartDate"],
    )
    # the file has two FAO series and "Annual value" rows with the same StartDate as January
    rates = rates[(rates["Element"] == "Local currency units per USD")
                  & (rates["Months"] != "Annual value")]
    return rates.rename(columns={"StartDate": "date", "Value": "uah_per_usd"})[["date", "uah_per_usd"]]


def price_vs_rate(commodity: str, unit: str) -> pd.DataFrame:
    """Median price and rate for the common months, both as an index: first month = 100."""
    median = median_by_month(select_prices(commodity, unit))
    median["month"] = median["date"].dt.to_period("M")
    rates = load_rates().assign(month=lambda d: d["date"].dt.to_period("M"))
    both = median.merge(rates[["month", "uah_per_usd"]], on="month", how="inner")
    if both.empty:
        return both
    both["ціна"] = both["price"] / both["price"].iloc[0] * 100
    both["курс"] = both["uah_per_usd"] / both["uah_per_usd"].iloc[0] * 100
    return both
```

(`ціна` is the column "price" and `курс` is the column "exchange rate".)

🤔 **Predict first:** who is right about bread made of first grade flour, from December 2018 to January 2026?

1. Taras: the price grew about as much as the dollar rate.
2. The price grew noticeably more than the rate.
3. The rate grew more than the price.

Run the final app:

```bash
python app.py
```

![The "Ціни і курс" page for milk in litres: the title "Ціна «Молоко» з 03.2014 зросла у 2.3 раза, курс долара — у 2.8 раза" (the price of milk grew 2.3 times since 03.2014, the dollar rate 2.8 times), a grey rate line and an orange price line](img/dash_final_kurs.png)

For bread made of first grade flour (86 common months, 12.2018 to 01.2026) the same page says: **the price grew 2.8 times, the dollar rate 1.5 times**. Bread prices rose faster. These two indices cannot tell us how much of the increase the exchange rate caused. For milk in 2014–2017 it is the opposite: the dollar grew more (2.8 times) than the price (2.3 times).

??? success "Check yourself"

    Option 2. `data.price_vs_rate("Bread (first grade flour)", "KG")` in the last common month gives a price index of 282 and a rate index of 154: price ×2.82, rate ×1.54. The indices show different rates of growth. But for milk in litres (45 months, 03.2014 to 12.2017) option 3 would be right: rate ×2.77, price ×2.33. One question gives different answers for different products, which is why the page has a menu and not one chart.

!!! warning "Typical mistake: `register_page` outside the app"
    Importing a page module before `Dash(..., use_pages=True)` is created, for example `import pages.home` in a test or a notebook, fails:

    ```text
    dash.exceptions.PageError: `dash.register_page()` must be called after app instantiation
    ```

    Dash imports the pages itself. In tests first `import app`, then `from pages import home`, as in `tests/test_callbacks.py`.

!!! warning "Typical mistake: duplicate months in the exchange rate"
    `exchange-rates_ukr.csv` has two FAO series (`Local currency units per USD` and `Standard local currency units per USD`) and yearly `Annual value` rows whose `StartDate` is 1 January, like the January row. Without filtering by `Element` and `Months`, 33 months appear in the file twice or three times (63 extra rows), and a `merge` by month blows up the table: the chart gets "saw tooth" jumps in January. We checked on bread: a naive `merge` of the median prices with the raw rate file gives **100 rows instead of 86**: 14 months of bread were silently doubled, without any error. So `load_rates()` drops both the second series and `Annual value`, and the test `test_rates_have_one_row_per_month` watches that it stays so.

### Page three. A map of Ukraine with Dash Leaflet { #leaflet }

“I’ve got twenty-two markets,” Solomiia said. “But twenty-one dots.”

“Which row did you lose?”

“That’s what I thought too. Then I clicked Kyiv.”

![Market map of Ukraine. In August 2026, 22 markets have 21 coordinate pairs.](img/dash_markets.png)

Run `python app.py` from `projects/dash_bread`. Open the [local map](http://127.0.0.1:8050/map) in a fresh session. For first-grade flour bread in August 2026, the median is **55.82 UAH/kg**. The purple point holds two WFP entries at `[50.45, 30.52]`. These are `Kyiv` at 67.53 and `Kyiv city` at 66.83 UAH/kg. Both observations contribute separately to the median.

#### Can you subtract two dots?

“Easy. I’ll take the July price at the same coordinates and subtract it from the August price.”

Anna wrote the July prices in the margin. `Kyiv`, 67.53. `Kyiv city`, 65.39.

“Which one goes with August’s 66.83?”

Solomiia had already written “−0.70”. Beside it she wrote “+1.44”.

“I was about to tell Marta bread got cheaper. Now it’s gone up. I used the right coordinates both times. **I don’t know whose price I subtracted.**”

“Fold up the map. Read me one row from the very beginning.”

“`Kyiv city`. July 65.39, August 66.83. Up 1.44 UAH/kg. And `Kyiv` was 67.53 both times. Zero change there. I’ll pair each market with its own July price before I put them on the map.”

“The market name is our **matching key** here. We’ve already picked one product and unit. In this file that leaves at most one quote per market per month.”

Taras drew three boxes in the margin. June, 50. July, blank. August, 50.

**What goes in the August Δ column?**

“A dash.” Solomiia covered June with her finger. “We have no July price. If the August price were missing, the market would be missing from the August table altogether.”

Check `with_changes`. It goes back **one calendar month** within the selected years. If the selection starts in January, the previous December is out of range. A dash alone can’t tell you whether the market missed a report.

On the overview page pick 2026 alone and first-grade flour bread. Open the map and switch to January. Now include 2025, click Show and select January 2026 again. Which dashes disappeared? The browser passes the selected years through `selection.data`. The month menu is rebuilt. When you change just the month, `show_markets` gets a new date and the same selection from `dcc.Store`. Clicking a dot opens the prices the server already sent.

#### Build the map one layer at a time

Open [pages/markets.py](https://github.com/NikoriakViktor/data-science-visualization/blob/main/projects/dash_bread/pages/markets.py) alongside the [Dash Leaflet authors’ example](https://github.com/emilhe/dash-leaflet). First run this smaller version as a separate file in `projects/dash_bread`.

```python
import json
from pathlib import Path
import dash_leaflet as dl
from dash import Dash

app = Dash(__name__)
border = json.loads(Path("ukraine.geojson").read_text(encoding="utf-8"))
app.layout = dl.Map([
    dl.GeoJSON(data=border, interactive=False),
    dl.CircleMarker(center=[50.45, 30.52], radius=9,
                    children=[dl.Tooltip("Kyiv"), dl.Popup("Kyiv · Kyiv city")]),
], center=[48.5, 31.2], zoom=5, style={"height": "65vh"})

if __name__ == "__main__":
    app.run(port=8051)
```

1. `dl.Map` defines the viewport. `65vh` means 65% of browser height. If the map disappears, check the container height. In the full app `bounds` fits Ukraine and `zoomSnap` allows fractional zoom.
2. `dl.GeoJSON` draws a local outline of Ukraine including Crimea. GeoJSON uses **longitude, latitude**. Leaflet’s `center` expects **latitude, longitude**. This background needs no key or tile service requests.
3. The circle’s radius is in pixels. Hover for a `Tooltip` and click for a `Popup`. Leaflet handles these in the browser. Displaying an existing price requires no server callback.

#### How the month reaches the map

Our `app.py` places `selection` beside `dash.page_container` in [Dash Pages](https://dash.plotly.com/urls). Navigation replaces the contents of the container. Product, unit and years stay in `selection.data`. Only these settings go into browser storage. Individual requests leave the shared cached DataFrame unchanged.

```mermaid
flowchart TD
    A["selection.data"] --> B["available_dates"]
    B --> C["map-date.options"]
    B --> D["map-date.value"]
    D --> E["show_markets"]
    A --> E
    E --> F["market-points.children"]
    E --> G["map-title.children"]
    E --> H["map-summary.children"]
    E --> I["market-table.children"]
```

Read the arrows as a debugging guide.

- `available_dates` builds label and value pairs. The display shows `08.2026`, the request carries `2026-08-15`. A new selection uses the latest available month within the years. An empty selection gives `([], None)`.
- `show_markets(day, selection)` receives both inputs. Dash sees the dependency through `map-date.value` and waits for the first callback. Changing only the month triggers the second. Check all four outputs.
- The server selects one snapshot, calculates the median before grouping, restores coordinates by original row index and groups points. Replacing `market-points.children` preserves the border and zoom. With no prices, return empty lists for markers and table. `PreventUpdate` would leave stale prices under a new filter.

**Why points?** WFP supplies market coordinates. A filled region might suggest we know the price in every village. Colour compares a market with **that month’s** median. It can change even when price stays flat. The table gives exact numbers without requiring a mouse hover.

---

**Try it yourself.** Open the map of Ukraine, change the month and trace the selection to the GeoJSON layer. How should a region with no price appear?

← [9. Dash tabs and shared data with dcc.Store](dash_09_store.md) · [11. Testing Dash data, callbacks and the interface](dash_11_tests.md) →
