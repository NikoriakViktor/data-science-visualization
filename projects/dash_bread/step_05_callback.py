"""Крок 5. Перший callback: обрав товар у меню → графік перемалювався."""
from dash import Dash, Input, Output, dcc, html

import data
import figures

data.load_prices()  # прогріваємо кеш до першого запиту

app = Dash(__name__)

app.layout = html.Div([
    html.H1("Хлібний кошик: ціни на хліб"),
    html.Label("Товар", htmlFor="commodity"),
    dcc.Dropdown(id="commodity", options=data.commodity_options(),
                 value=data.DEFAULT_COMMODITY, clearable=False),
    dcc.Graph(id="trend"),
])


@app.callback(
    Output("trend", "figure"),      # куди покласти результат: властивість figure компонента trend
    Input("commodity", "value"),    # що слухати: властивість value меню commodity
)
def update_trend(commodity):
    unit = data.units_for(commodity)[0]   # поки беремо першу одиницю; одиниці — у кроці 7
    prices = data.select_prices(commodity, unit)
    return figures.trend_figure(prices, commodity, unit)


if __name__ == "__main__":
    app.run(debug=True)
