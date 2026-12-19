"""Крок 1. Найменший Dash-застосунок: один заголовок у браузері."""
from dash import Dash, html

app = Dash(__name__)
app.layout = html.H1("Хлібний кошик: ціни на хліб")

if __name__ == "__main__":
    app.run(debug=True)  # → http://127.0.0.1:8050
