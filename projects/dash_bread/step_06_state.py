"""Крок 6. Кілька входів, State і кнопка: рахуємо лише тоді, коли користувач натиснув «Показати»."""
from dash import Dash, Input, Output, State, dcc, html
from dash.exceptions import PreventUpdate

import data
import figures

data.load_prices()
FIRST_YEAR, LAST_YEAR = data.year_bounds()

app = Dash(__name__)

app.layout = html.Div([
    html.H1("Хлібний кошик: ціни на хліб"),
    html.Label("Товар", htmlFor="commodity"),
    dcc.Dropdown(id="commodity", options=data.commodity_options(), value=data.DEFAULT_COMMODITY),
    html.Label("Роки", htmlFor="years"),
    dcc.RangeSlider(id="years", min=FIRST_YEAR, max=LAST_YEAR, step=1,
                    value=[FIRST_YEAR, LAST_YEAR],
                    marks={y: str(y) for y in range(FIRST_YEAR, LAST_YEAR + 1, 2)}),
    html.Button("Показати", id="show", n_clicks=0),
    html.P(id="message"),
    # prevent_initial_call нижче означає: на старті callback не викликається,
    # тож початковий графік кладемо в layout одразу
    dcc.Graph(id="trend", figure=figures.trend_figure(
        data.select_prices(data.DEFAULT_COMMODITY, data.DEFAULT_UNIT),
        data.DEFAULT_COMMODITY, data.DEFAULT_UNIT)),
])


@app.callback(
    Output("trend", "figure"),
    Output("message", "children"),
    Input("show", "n_clicks"),          # тригер: лише кнопка
    State("commodity", "value"),        # State: читаємо значення, але не реагуємо на зміну
    State("years", "value"),
    prevent_initial_call=True,
)
def update_trend(n_clicks, commodity, years):
    if not commodity:                   # меню очистили хрестиком → нічого не міняємо
        raise PreventUpdate
    unit = data.units_for(commodity)[0]
    prices = data.select_prices(commodity, unit, years)
    message = f"Натискань: {n_clicks}. Показано {years[0]}–{years[1]}, рядків: {len(prices)}."
    return figures.trend_figure(prices, commodity, unit), message


if __name__ == "__main__":
    app.run(debug=True)
