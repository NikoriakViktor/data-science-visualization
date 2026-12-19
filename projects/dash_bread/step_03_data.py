"""Крок 3. Дані: читаємо CSV один раз при старті й наповнюємо меню з даних."""
from dash import Dash, dcc, html

import data

prices = data.load_prices()            # ~40 мс один раз; далі — з кешу lru_cache
first_year, last_year = data.year_bounds()

app = Dash(__name__)

app.layout = html.Div([
    html.H1("Хлібний кошик: ціни на хліб"),
    html.P(f"У даних {len(prices):,} цін на {prices['commodity'].nunique()} продуктів "
           f"з {prices['market'].nunique()} ринків, {first_year}–{last_year}.".replace(",", " ")),
    html.Label("Товар", htmlFor="commodity"),
    dcc.Dropdown(id="commodity", options=data.commodity_options(),
                 value=data.DEFAULT_COMMODITY, clearable=False),
    dcc.Graph(id="trend"),
])

if __name__ == "__main__":
    app.run(debug=True)
