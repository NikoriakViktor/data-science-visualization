"""Bistro Analytics на Dash: усі кроки разом."""
import csv
import io

from dash import Dash, Input, Output, State, ctx, dcc, html, no_update

from components import DAY_OPTIONS, DROPDOWN_LABELS, kpi_cards
from figures import METRICS, bills_figure, day_figure
from pipeline import DAY_UA, Order, calc_kpis, enrich_all, group_by_day, load_orders
from uploads import parse_upload

demo = load_orders()


def choose(rows, days):
    """Чеки зі сховища (або демонстраційні) за обраними днями."""
    orders = [Order(*row) for row in rows] if rows else demo
    return enrich_all([o for o in orders if o.day in (days or [])])


def report_csv(by_day) -> str:
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["день", "виручка", "чайові", "чеків", "середній чек"])
    writer.writerows([r["day_ua"], r["revenue"], r["tips"], r["orders"], r["avg_bill"]] for r in by_day)
    return "\ufeff" + out.getvalue()                  # BOM: Excel відкриє кирилицю правильно


app = Dash(__name__, title="Bistro Analytics")
server = app.server                                   # його запускає gunicorn

app.layout = html.Main([
    dcc.Store(id="orders"),
    dcc.Store(id="day"),
    dcc.Download(id="download"),
    html.H1("Bistro Analytics"),
    html.Div([
        dcc.Upload(id="upload", children=html.Button("Завантажити свій CSV"), accept=".csv"),
        html.Button("Звіт за днями", id="report"),
        html.Button("Усі дні", id="reset"),
    ], className="actions"),
    html.P("Демонстраційні дані, чеків: 244", id="message"),
    dcc.Dropdown(id="days", options=DAY_OPTIONS, value=list(DAY_UA), multi=True, labels=DROPDOWN_LABELS),
    html.Div(id="kpis", className="kpis"),
    dcc.RadioItems(id="metric", options=METRICS, value="revenue", inline=True),
    html.Div([dcc.Graph(id="by-day"), dcc.Graph(id="bills")], className="charts"),
])


@app.callback(
    Output("orders", "data"), Output("message", "children"),
    Input("upload", "contents"), State("upload", "filename"),
    prevent_initial_call=True,
)
def accept_file(contents, filename):
    try:
        orders = parse_upload(contents)
    except ValueError as error:
        return no_update, f"{filename} не прийнято: {error}"
    return orders, f"{filename}, чеків: {len(orders)}"


@app.callback(
    Output("day", "data"),
    Input("by-day", "clickData"), Input("reset", "n_clicks"),
    Input("days", "value"), Input("orders", "data"),
    prevent_initial_call=True,
)
def choose_day(click, *_):
    """Клік обирає день; кнопка, новий фільтр і новий файл повертають «усі дні»."""
    return click["points"][0]["customdata"] if ctx.triggered_id == "by-day" else None


@app.callback(Output("kpis", "children"), Input("orders", "data"), Input("days", "value"))
def update_kpis(rows, days):
    return kpi_cards(calc_kpis(choose(rows, days)))


@app.callback(
    Output("by-day", "figure"),
    Input("orders", "data"), Input("days", "value"), Input("metric", "value"), Input("day", "data"),
)
def update_by_day(rows, days, metric, day):
    return day_figure(group_by_day(choose(rows, days)), metric, day)


@app.callback(
    Output("bills", "figure"),
    Input("orders", "data"), Input("days", "value"), Input("day", "data"),
)
def update_bills(rows, days, day):
    bills = [o.total_bill for o in choose(rows, days) if day in (None, o.day)]
    return bills_figure(bills, f"{DAY_UA.get(day, day) if day else 'Усі обрані дні'}, чеків: {len(bills)}")


@app.callback(
    Output("download", "data"),
    Input("report", "n_clicks"), State("orders", "data"), State("days", "value"),
    prevent_initial_call=True,
)
def download_report(_, rows, days):
    return {"content": report_csv(group_by_day(choose(rows, days))), "filename": "bistro_report.csv"}


if __name__ == "__main__":
    app.run(debug=True)
