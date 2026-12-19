"""Крок 7. Ланцюжок callbacks: товар → доступні одиниці → графік."""
from dash import Dash, Input, Output, State, dcc, html

import data
import figures

data.load_prices()
FIRST_YEAR, LAST_YEAR = data.year_bounds()

app = Dash(__name__)

app.layout = html.Div([
    html.H1("Хлібний кошик: ціни на хліб"),
    html.Label("Товар", htmlFor="commodity"),
    dcc.Dropdown(id="commodity", options=data.commodity_options(),
                 value=data.DEFAULT_COMMODITY, clearable=False),
    html.Label("Одиниця", htmlFor="unit"),
    dcc.Dropdown(id="unit", clearable=False),       # options і value заповнить callback
    html.Label("Роки", htmlFor="years"),
    dcc.RangeSlider(id="years", min=FIRST_YEAR, max=LAST_YEAR, step=1,
                    value=[FIRST_YEAR, LAST_YEAR],
                    marks={y: str(y) for y in range(FIRST_YEAR, LAST_YEAR + 1, 2)}),
    html.Button("Показати", id="show", n_clicks=0),
    dcc.Graph(id="trend"),
])


@app.callback(
    Output("unit", "options"),
    Output("unit", "value"),
    Input("commodity", "value"),
    State("unit", "value"),
)
def update_units(commodity, current_unit):
    """Ланка 1: у молока є і KG, і L, у цукру — лише KG."""
    units = data.units_for(commodity)
    return units, current_unit if current_unit in units else units[0]


@app.callback(
    Output("trend", "figure"),
    Input("unit", "value"),            # ланка 2: спрацює ПІСЛЯ update_units
    Input("show", "n_clicks"),         # роки застосовуємо кнопкою
    State("commodity", "value"),
    State("years", "value"),
)
def update_trend(unit, n_clicks, commodity, years):
    prices = data.select_prices(commodity, unit, years)
    return figures.trend_figure(prices, commodity, unit)


if __name__ == "__main__":
    app.run(debug=True)
