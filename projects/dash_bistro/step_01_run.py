"""Крок 1. Найменша сторінка: заголовок і кількість чеків."""
from dash import Dash, html

from pipeline import load_orders

orders = load_orders()

app = Dash(__name__)
app.layout = html.Div([
    html.H1("Bistro Analytics"),
    html.P(f"Чеків у базі: {len(orders)}"),
])

if __name__ == "__main__":
    app.run(debug=True)
