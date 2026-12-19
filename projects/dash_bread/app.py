"""Фінальний дашборд «Хлібний кошик»: дві сторінки, спільний вибір товару в dcc.Store.

Запуск для розробки:   python app.py              → http://127.0.0.1:8050
Запуск як на сервері:  gunicorn app:server -b 0.0.0.0:8050
"""
import os

import dash
from dash import Dash, dcc, html

import data

# Дані читаємо один раз — під час імпорту, ще до першого запиту.
data.load_prices()
data.load_rates()

app = Dash(__name__, use_pages=True, title="Хлібний кошик · ціни")
server = app.server  # Flask-застосунок: саме його запускає gunicorn

app.layout = html.Div(
    className="page",
    children=[
        html.Header(
            className="header",
            children=[
                html.H1("Хлібний кошик: куди везти хліб"),
                html.Nav(
                    className="nav",
                    children=[dcc.Link(page["name"], href=page["relative_path"])
                              for page in dash.page_registry.values()],
                ),
            ],
        ),
        # Вибір товару живе тут, поза сторінками, тож переживає перехід між ними.
        dcc.Store(
            id="selection",
            storage_type="session",
            data={"commodity": data.DEFAULT_COMMODITY, "unit": data.DEFAULT_UNIT,
                  "years": list(data.year_bounds())},
        ),
        dash.page_container,
        html.Footer("Дані: WFP через HDX, курс — FAO. Регіональні ринки, роздрібні ціни, грн.",
                    className="footer"),
    ],
)

if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", 8050)))
