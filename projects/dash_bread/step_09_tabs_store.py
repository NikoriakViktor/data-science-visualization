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
