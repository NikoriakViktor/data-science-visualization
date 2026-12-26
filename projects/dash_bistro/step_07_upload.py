"""Крок 7. Свій файл: чеки кожної людини лежать у її браузері."""
from dash import Dash, Input, Output, State, dcc, html, no_update

from components import kpi_cards
from pipeline import Order, calc_kpis, enrich_all, load_orders
from uploads import parse_upload

demo = load_orders()

app = Dash(__name__)
app.layout = html.Div([
    dcc.Store(id="orders"),                           # None — показуємо демонстраційні чеки
    html.H1("Bistro Analytics"),
    dcc.Upload(id="upload", children=html.Button("Завантажити свій CSV"), accept=".csv"),
    html.P("Демонстраційні дані", id="message"),
    html.Div(id="kpis", className="kpis"),
])


@app.callback(
    Output("orders", "data"),
    Output("message", "children"),
    Input("upload", "contents"),
    State("upload", "filename"),
    prevent_initial_call=True,
)
def accept_file(contents, filename):
    try:
        orders = parse_upload(contents)
    except ValueError as error:                       # UnicodeDecodeError теж ValueError
        return no_update, f"{filename} не прийнято: {error}"
    return orders, f"{filename}, чеків: {len(orders)}"


@app.callback(Output("kpis", "children"), Input("orders", "data"))
def update_kpis(rows):
    orders = [Order(*row) for row in rows] if rows else demo   # зі сховища повертаються списки
    return kpi_cards(calc_kpis(enrich_all(orders)))


if __name__ == "__main__":
    app.run(debug=True)
