# Dash tabs and shared data with dcc.Store

Lesson 9/12 · [Setup](dash.md#setup) · [Project files](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

From the project directory run `python step_09_tabs_store.py`.

## Step 9. Tabs and `dcc.Store` { #step-9 }

Taras set his phone beside Solomiia’s. Both screens showed the same dashboard.

“I’ll keep one note of what we chose,” she said.

“I’ve already ordered coffee.” Taras pointed to the cups. “I forgot which one I put sugar in.”

“Please tell me you didn’t label the tray.”

He turned it around. On the edge someone had written “One without sugar”.

Solomiia laughed and put her pen down.

“I know all about the tray and nothing about my cup. Our product choice has the same problem. Where can we keep the note without writing over each other’s choices?”

Anna slid a phone towards each of them.

“In our own browsers! Both tabs inside my dashboard can read my choice. Taras keeps his.”

“Dash has **`dcc.Store`** for that.”

Solomiia chose milk and asked Taras if his screen still showed oil.

Now two "pictures" of the same data: the trend over time and the markets on the last date. Instead of two charts one under another we use **tabs**, `dcc.Tabs`: the value of the active tab (`tabs.value`) is one more `Input`.

A global Python variable will not do: the server serves many users, and they would overwrite each other's choice (see the reference page, ["Anti-patterns"](../reference/dash_architecture.md#9-anti-patterns-very-important)). For this there is **`dcc.Store`**, an invisible component that keeps JSON in each user's browser:

- `save_selection` is the **only** one that writes into `selection.data`;
- `update_kpis` and `update_graph` only read it (`Input("selection", "data")`).

```python title="step_09_tabs_store.py"
"""Step 9. dcc.Tabs and dcc.Store: the choice is saved once, several callbacks read it."""
from dash import Dash, Input, Output, State, dcc, html
from dash.exceptions import PreventUpdate

import data
import figures
from components import kpi_cards

data.load_prices()
FIRST_YEAR, LAST_YEAR = data.year_bounds()
DEFAULT = {"commodity": data.DEFAULT_COMMODITY, "unit": data.DEFAULT_UNIT,
           "years": [FIRST_YEAR, LAST_YEAR]}

app = Dash(__name__)

app.layout = html.Div(className="page", children=[
    html.H1("Хлібний кошик: куди везти хліб"),
    dcc.Store(id="selection", data=DEFAULT),   # shared state: what is chosen now
    html.Div(className="controls", children=[
        html.Div([html.Label("Товар", htmlFor="commodity"),
                  dcc.Dropdown(id="commodity", options=data.commodity_options(),
                               value=data.DEFAULT_COMMODITY, clearable=False)],
                 className="control control-wide"),
        html.Div([html.Label("Одиниця", htmlFor="unit"),
                  dcc.Dropdown(id="unit", clearable=False)], className="control"),
        html.Div([html.Label("Роки", htmlFor="years"),
                  dcc.RangeSlider(id="years", min=FIRST_YEAR, max=LAST_YEAR, step=1,
                                  value=[FIRST_YEAR, LAST_YEAR],
                                  marks={y: str(y) for y in range(FIRST_YEAR, LAST_YEAR + 1, 2)})],
                 className="control control-wide"),
        html.Button("Показати", id="show", n_clicks=0, className="button"),
    ]),
    html.Div(id="kpis", className="kpis"),
    dcc.Tabs(id="tabs", value="trend", children=[
        dcc.Tab(label="Динаміка цін", value="trend"),
        dcc.Tab(label="Ринки зараз", value="markets"),
    ]),
    dcc.Loading(dcc.Graph(id="main-graph", config={"displayModeBar": False})),
])


@app.callback(
    Output("unit", "options"),
    Output("unit", "value"),
    Input("commodity", "value"),
    State("unit", "value"),
)
def update_units(commodity, current_unit):
    units = data.units_for(commodity)
    return units, current_unit if current_unit in units else units[0]


@app.callback(
    Output("selection", "data"),
    Input("unit", "value"),
    Input("show", "n_clicks"),
    State("commodity", "value"),
    State("years", "value"),
    prevent_initial_call=True,
)
def save_selection(unit, n_clicks, commodity, years):
    """The only place that writes to the Store. Other callbacks only read selection."""
    if not commodity or not unit:
        raise PreventUpdate
    return {"commodity": commodity, "unit": unit, "years": years}


@app.callback(Output("kpis", "children"), Input("selection", "data"))
def update_kpis(selection):
    prices = data.select_prices(selection["commodity"], selection["unit"], selection["years"])
    return kpi_cards(prices, selection["unit"])


@app.callback(Output("main-graph", "figure"), Input("tabs", "value"), Input("selection", "data"))
def update_graph(tab, selection):
    prices = data.select_prices(selection["commodity"], selection["unit"], selection["years"])
    if tab == "markets":
        return figures.market_bar_figure(prices, selection["commodity"], selection["unit"])
    return figures.trend_figure(prices, selection["commodity"], selection["unit"])


if __name__ == "__main__":
    app.run(debug=True)
```

The tabs are `Динаміка цін` (Price trend) and `Ринки зараз` (Markets now).

The second tab uses a new figure, horizontal bars with one accent:

```python title="figures.py: markets on the last date"
def market_bar_figure(prices: pd.DataFrame, commodity: str, unit: str) -> go.Figure:
    """Prices on the last date by market; the most expensive in the accent colour, the rest grey."""
    if prices.empty:
        return empty_figure("Немає цін для цього вибору")
    latest = data.latest_by_market(prices)
    top = latest.iloc[-1]
    median = latest["price"].median()
    u = data.unit_label(unit)
    title = (f"Найдорожче — {top['market']}: {top['price']:.2f} грн/{u}, "
             f"на {(top['price'] / median - 1) * 100:.0f}% вище медіани ({top['date']:%m.%Y})")
    colors = [ACCENT if m == top["market"] else GREY for m in latest["market"]]
    fig = px.bar(latest, x="price", y="market", orientation="h")
    fig.update_traces(marker_color=colors, hovertemplate="%{y}: %{x:.2f} грн<extra></extra>")
    fig.add_vline(x=median, line_dash="dot", line_color=TEXT, line_width=1.5, opacity=0.8,
                  annotation_text=f"медіана {median:.2f}", annotation_position="bottom right")
    fig.update_xaxes(title=f"грн за {u}")
    fig.update_yaxes(title=None)
    return _style(fig, title).update_layout(height=max(420, 22 * len(latest)))
```

The title template reads "The most expensive: market X UAH/unit, N% above the median (date)".

🤔 **Predict first:** Marta Petrivna changes nothing in the filters and only switches the tab from `Динаміка цін` to `Ринки зараз`. How many callbacks will the server run?

1. Four, as when the page opens: units, Store, KPI, chart.
2. Two: KPI and chart.
3. One: only the chart.

Choose oil and the `Ринки зараз` tab:

![Step 9: "Олія соняшникова" (sunflower oil), L; KPIs 99.65 UAH, +23.1%, Kyiv city, 23 markets; the "Ринки зараз" tab with bars by market, the most expensive Kyiv city in orange, a dotted median line at 99.65](img/dash_step_09_tabs_store.png)

??? success "Check yourself"

    Option 3. In a browser (Playwright) opening the page gave four requests: `unit` → `selection.data` → `kpis.children` and `main-graph.figure`. Switching the tab is **one** request, `main-graph.figure` with a changed `tabs.value`. `tabs.value` is an input only of `update_graph`, and `selection.data` did not change, so the KPIs are not recalculated. Changing the product gives four requests again: the chain goes from units to the Store and on to both readers.

`dcc.Loading` around the chart shows a spinner while the callback computes. What is best to put into the `Store`: a **small choice** (product, unit, years: a few dozen bytes), not a filtered table, because the `Store` travels as JSON between browser and server on every call. More in the reference page, ["Caching with dcc.Store"](../reference/dash_architecture.md#caching-with-dccstore).

!!! warning "Typical mistake: two callbacks write to one Output"
    If you write `selection.data` from two different callbacks, the browser shows:

    ```text
    Duplicate callback outputs
    In the callback for output(s):
      out.children
    Output 0 (out.children) is already in use.
    To resolve this, set `allow_duplicate=True` on
    duplicate outputs, or combine the outputs into
    one callback function, distinguishing the trigger
    by using `dash.callback_context` if necessary.
    ```

    The simplest way is as in step 9: one "writer" callback with several `Input`s, and if you need to know which one started it, `dash.ctx.triggered_id` tells you.

---

**Try it yourself.** Build two views of the same prices. After switching products, check that both views use the same selection from dcc.Store.

← [8. Dash KPI cards and CSS](dash_08_kpi.md) · [10. Dash Pages and a map of Ukraine with Dash Leaflet](dash_10_pages.md) →
