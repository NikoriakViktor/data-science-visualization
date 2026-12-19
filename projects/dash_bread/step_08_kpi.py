"""Крок 8. KPI-картки і стилі: чотири числа над графіком, CSS — з assets/style.css."""
from dash import Dash, Input, Output, State, dcc, html

import data
import figures
from components import kpi_cards

data.load_prices()
FIRST_YEAR, LAST_YEAR = data.year_bounds()

app = Dash(__name__)  # усі .css з теки assets/ поруч підключаться самі

app.layout = html.Div(className="page", children=[
    html.H1("Хлібний кошик: куди везти хліб"),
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
    dcc.Graph(id="trend", config={"displayModeBar": False}),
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
    Output("trend", "figure"),
    Output("kpis", "children"),        # один callback — два виходи з тих самих даних
    Input("unit", "value"),
    Input("show", "n_clicks"),
    State("commodity", "value"),
    State("years", "value"),
)
def update_dashboard(unit, n_clicks, commodity, years):
    prices = data.select_prices(commodity, unit, years)
    return figures.trend_figure(prices, commodity, unit), kpi_cards(prices, unit)


if __name__ == "__main__":
    app.run(debug=True)
