"""Крок 2. Layout — дерево компонентів: html.* для розмітки, dcc.* для інтерактиву."""
from dash import Dash, dcc, html

app = Dash(__name__)

app.layout = html.Div([
    html.H1("Хлібний кошик: ціни на хліб"),
    html.P("Марта Петрівна хоче бачити, як змінилась ціна хліба і де він найдорожчий."),
    html.Label("Товар", htmlFor="commodity"),
    dcc.Dropdown(
        id="commodity",
        options=[
            {"label": "Хліб (борошно 1 ґатунку)", "value": "Bread (first grade flour)"},
            {"label": "Хліб житній", "value": "Bread (rye)"},
            {"label": "Цукор", "value": "Sugar"},
        ],
        value="Bread (first grade flour)",
        clearable=False,
    ),
    dcc.Graph(id="trend"),  # поки порожній: графік додамо в кроці 4
])

if __name__ == "__main__":
    app.run(debug=True)
