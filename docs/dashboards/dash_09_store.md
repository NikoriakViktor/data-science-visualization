# Вкладки й спільні дані в dcc.Store

Урок 9/12 · [Підготовка](dash.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

У папці проєкту виконай `python step_09_tabs_store.py`.

## Крок 9. Вкладки і `dcc.Store` { #step-9 }

Тарас поклав свій телефон поряд із Соломіїним. На обох світився той самий дашборд.

— Я залишу нам одну записку, що ми вибрали, — сказала вона.

— А я вже замовив каву, — Тарас показав на два горнятка. — І забув, у яке поклав цукор.

— Тільки не кажи, що ти підписав тацю.

Він повернув її. На краю справді було написано «Одна без цукру».

Соломія засміялася й відклала ручку.

— Знаю все про тацю і нічого про своє горнятко. З вибором товару вийде так само. Де тримати записку, щоб ми не переписували її одне одному?

Анна посунула до кожного по телефону.

— У кожного в браузері! Тоді дві вкладки мого дашборду читатимуть мій вибір, а Тарасів залишиться в нього.

— У Dash для цього є **`dcc.Store`**.

Соломія вибрала молоко й попросила Тараса перевірити, чи лишилася на його екрані олія.

Тепер дві «картинки» з тих самих даних: динаміка в часі і ринки на останню дату. Замість двох графіків один під одним — **вкладки** `dcc.Tabs`: значення активної вкладки (`tabs.value`) — це ще один `Input`.

Глобальна змінна Python не підходить — сервер обслуговує багатьох користувачів, і вони перезаписували б вибір одне одного (про це — у довіднику, [«Anti-patterns»](../reference/dash_architecture.md#9-anti-patterns-дуже-важливо)). Для цього є **`dcc.Store`** — невидимий компонент, що тримає JSON у браузері кожного користувача:

- `save_selection` — **єдиний**, хто пише в `selection.data`;
- `update_kpis` і `update_graph` лише читають його (`Input("selection", "data")`).

```python title="step_09_tabs_store.py"
"""Крок 9. Вкладки dcc.Tabs і dcc.Store: вибір зберігається один раз, його читають кілька callbacks."""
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
    dcc.Store(id="selection", data=DEFAULT),   # спільний стан: що зараз обрано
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
    """Єдине місце, що пише у Store. Решта callbacks лише читають selection."""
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

Друга вкладка використовує нову фігуру — горизонтальні стовпці з одним акцентом:

```python title="figures.py — ринки на останню дату"
def market_bar_figure(prices: pd.DataFrame, commodity: str, unit: str) -> go.Figure:
    """Ціни на останню дату по ринках; найдорожчий — акцентом, решта сірі."""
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

🤔 **Як думаєш:** Марта Петрівна нічого не міняє у фільтрах, лише перемикає вкладку з «Динаміка цін» на «Ринки зараз». Скільки callbacks виконає сервер?

1. Чотири, як при відкритті сторінки: одиниці, Store, KPI, графік.
2. Два: KPI і графік.
3. Один: лише графік.

Обираємо олію, вкладка «Ринки зараз»:

![Крок 9: «Олія соняшникова», л; KPI 99.65 грн, +23.1%, Kyiv city, 23 ринки; вкладка «Ринки зараз» — стовпці по ринках, найдорожчий Kyiv city помаранчевий, пунктир медіани 99.65](img/dash_step_09_tabs_store.png)

??? success "Перевір себе"

    Варіант 3. У браузері (Playwright) відкриття сторінки дало чотири запити: `unit` → `selection.data` → `kpis.children` і `main-graph.figure`. Перемикання вкладки — **один** запит, `main-graph.figure` зі зміненим `tabs.value`. `tabs.value` — вхід лише `update_graph`, а `selection.data` не змінився, тож KPI не перераховуються. Зміна товару знову дає чотири запити: ланцюжок проходить від одиниць до Store і далі до обох читачів.

`dcc.Loading` навколо графіка показує спінер, поки callback рахує. Що краще класти у `Store`: **маленький вибір** (товар, одиниця, роки — кілька десятків байтів), а не відфільтровану таблицю: `Store` їде JSON-ом між браузером і сервером при кожному виклику. Більше — у довіднику, [«Caching через dcc.Store»](../reference/dash_architecture.md#caching-кешування-через-dccstore).

!!! warning "Типова помилка: два callbacks пишуть в один Output"
    Якщо записувати `selection.data` з двох різних callbacks, у браузері з'явиться:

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

    Найпростіше — як у кроці 9: один callback-«записувач» з кількома `Input`, а хто саме його запустив, за потреби видно з `dash.ctx.triggered_id`.

---

**Перевір самостійно.** Побудуй два подання одного набору цін. Після зміни товару перевір, чи таблиця й графік використовують ту саму вибірку.

← [8. Картки KPI та CSS у Dash](dash_08_kpi.md) · [10. Dash Pages і карта України з Dash Leaflet](dash_10_pages.md) →
