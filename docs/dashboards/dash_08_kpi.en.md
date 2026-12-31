# Dash KPI cards and CSS

Lesson 8/12 · [Setup](dash.md#setup) · [Project files](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

From the project directory run `python step_08_kpi.py`.

## Step 8. KPI cards and styles { #step-8 }

“I’ll call the card Today’s price.”

“When did the last figures come in?” Anna asked.

Solomiia looked at the date under the last point.

“I opened the file today… I don’t know what bread costs today.”

Anna unfolded a receipt.

“If you find it in a week, which date goes in your report?”

“The one printed on the receipt. I’ll show the observation date beside the price.”

“That tells readers about **data freshness**.”

Solomiia went back to the market count. That card needed a date too.

Marta Petrivna looks at the lines and says: "Nice, but how much does bread cost *now*? I need a number for the meeting." Anna asks herself: "Which four numbers will Marta Petrivna read in five seconds, and can I count them from the same selection as the chart?"

Marta Petrivna needs **numbers**, not only lines: how much it costs now, how much it grew in a year, where it is the most expensive. We compute them in `data.py`, an ordinary pandas function without Dash:

```python title="data.py: KPIs"
def latest_by_market(prices: pd.DataFrame) -> pd.DataFrame:
    """Prices on the last date, from the cheapest market to the most expensive."""
    last = prices["date"].max()
    return prices[prices["date"] == last].sort_values("price")


def kpis(prices: pd.DataFrame) -> dict:
    """Four numbers for the cards: the last median, the change over a year, the most expensive market, the number of markets."""
    if prices.empty:
        return {}
    median = median_by_month(prices).set_index("date")["price"]
    last_date = median.index.max()
    year_ago = last_date - pd.DateOffset(years=1)
    change = None
    if year_ago in median.index:
        change = (median[last_date] / median[year_ago] - 1) * 100
    latest = latest_by_market(prices)
    top = latest.iloc[-1]
    return {
        "date": last_date,
        "median": float(median[last_date]),
        "change_pct": None if change is None else float(change),
        "top_market": top["market"],
        "top_price": float(top["price"]),
        "markets": int(latest["market"].nunique()),
    }
```

`components.py` draws a card: a piece of layout returned by a function.

```python title="components.py"
"""Small repeating pieces of the interface: KPI cards."""
from dash import html

import data


def kpi_card(title: str, value: str, note: str, accent: bool = False) -> html.Div:
    return html.Div(className="kpi kpi-accent" if accent else "kpi", children=[
        html.Div(title, className="kpi-title"),
        html.Div(value, className="kpi-value"),
        html.Div(note, className="kpi-note"),
    ])


def kpi_cards(prices, unit: str) -> list:
    """Four cards from data.kpis(); if there is no data, one hint card."""
    k = data.kpis(prices)
    if not k:
        return [kpi_card("Немає даних", "—", "зміни товар або роки")]
    u = data.unit_label(unit)
    change = "—" if k["change_pct"] is None else f"{k['change_pct']:+.1f}%"
    return [
        kpi_card("Медіана по ринках", f"{k['median']:.2f} грн", f"за {u}, {k['date']:%m.%Y}"),
        kpi_card("За рік", change, "зміна медіани"),
        kpi_card("Найдорожче", k["top_market"], f"{k['top_price']:.2f} грн/{u}", accent=True),
        kpi_card("Ринків у даних", str(k["markets"]), "на останню дату"),
    ]
```

The card titles mean "Median across markets", "Over the year", "The most expensive" and "Markets in the data"; the empty card says "No data: change the product or the years".

One callback now has **two outputs** from the same filtered data, the chart and the cards, so the filter runs once:

```python title="step_08_kpi.py: new compared with step 7"
@app.callback(
    Output("trend", "figure"),
    Output("kpis", "children"),        # one callback, two outputs from the same data
    Input("unit", "value"),
    Input("show", "n_clicks"),
    State("commodity", "value"),
    State("years", "value"),
)
def update_dashboard(unit, n_clicks, commodity, years):
    prices = data.select_prices(commodity, unit, years)
    return figures.trend_figure(prices, commodity, unit), kpi_cards(prices, unit)
```

The full file is [`step_08_kpi.py`](https://github.com/NikoriakViktor/data-science-visualization/blob/main/projects/dash_bread/step_08_kpi.py): the layout is the same as in step 7, but every block got a `className`, and an `html.Div(id="kpis", className="kpis")` appeared above the chart.

**Styles.** Dash automatically loads all `.css` and `.js` files from the `assets/` folder next to the app, without `<link>` and without external CDNs. The classes from CSS are switched on with `className=` in the components. (The comments inside this file are in Ukrainian: the first says Dash loads all `.css` from `assets/` by itself, the second that the variables are Dash 4 colours for tabs, the slider and the menu.)

```css title="assets/style.css"
/* Dash підключає всі .css з теки assets/ автоматично — без <link> і без CDN. */
:root {
  --accent: #eb6834;
  --text: #2f2e2b;
  --muted: #6b6a66;
  --line: #e3e2de;
  --bg: #faf9f7;
  /* змінні Dash 4: акцентний колір вкладок, слайдера й меню */
  --Dash-Fill-Interactive-Strong: var(--accent);
}

body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
}

.page { max-width: 1180px; margin: 0 auto; padding: 16px 24px 32px; }

.header { display: flex; align-items: baseline; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
.header h1 { font-size: 24px; margin: 8px 0; }
.nav a { margin-left: 16px; color: var(--muted); text-decoration: none; font-weight: 600; }
.nav a:hover { color: var(--accent); }

.controls {
  display: flex; gap: 16px; align-items: flex-end; flex-wrap: wrap;
  background: #fff; border: 1px solid var(--line); border-radius: 8px; padding: 12px 16px; margin: 12px 0;
}
.control { min-width: 140px; }
.control-wide { flex: 1 1 260px; }
.control label { display: block; font-size: 13px; color: var(--muted); margin-bottom: 4px; }

.button {
  background: var(--accent); color: #fff; border: 0; border-radius: 6px;
  padding: 9px 20px; font-weight: 600; cursor: pointer;
}
.button:hover { filter: brightness(0.95); }

.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin: 12px 0; }
.kpi { background: #fff; border: 1px solid var(--line); border-radius: 8px; padding: 12px 16px; }
.kpi-accent { border-left: 4px solid var(--accent); }
.kpi-title { font-size: 13px; color: var(--muted); }
.kpi-value { font-size: 26px; font-weight: 700; margin: 4px 0; }
.kpi-accent .kpi-value { color: #b84a1c; }
.kpi-note { font-size: 13px; color: var(--muted); }

.lead { max-width: 760px; }
.note { color: var(--muted); font-size: 14px; }
.footer { margin-top: 24px; color: var(--muted); font-size: 13px; }
```

`--Dash-Fill-Interactive-Strong` is the CSS variable with which Dash 4 paints the active tab, the slider and the selected menu item (purple by default). We override it, and the whole interface takes the book's orange accent.

![Step 8: the filter panel in a white card, the "Показати" button, four KPIs (55.82 UAH, +19.6%, Khmelnytskiy with an orange border, 22 markets) and the trend chart](img/dash_step_08_kpi.png)

The third answer: **the most expensive bread is in Khmelnytskyi, 73.35 UAH/kg, with a median of 55.82**; over a year the median grew by 19.6%.

!!! warning "`assets/` affects all apps in the folder"
    The `assets/` folder is tied to the folder of the file that has `Dash(__name__)`, not to a particular step. So in the cloned repository the styles (light background, font) are already visible in steps 1–7: all `step_*.py` files lie next to `assets/`. If your app is in a subfolder and the styles did not load, check that `assets/` lies next to the file that creates `Dash`.

---

**Try it yourself.** Compare a KPI with the last chart point. Decide which date to display beside the price when data arrives late.

← [7. Chained callbacks and dependent filters in Dash](dash_07_chain.md) · [9. Dash tabs and shared data with dcc.Store](dash_09_store.md) →
