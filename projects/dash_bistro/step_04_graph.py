"""Крок 4. Дві функції: кожна дія викликає лише те, що від неї залежить."""
from dash import Dash, Input, Output, dcc, html

from components import DAY_OPTIONS, kpi_cards
from figures import METRICS, day_figure
from pipeline import DAY_UA, calc_kpis, enrich_all, group_by_day, load_orders

rich = enrich_all(load_orders())


def choose(days):
    return [o for o in rich if o.day in (days or [])]


app = Dash(__name__)
app.layout = html.Div([
    html.H1("Bistro Analytics"),
    dcc.Dropdown(id="days", options=DAY_OPTIONS, value=list(DAY_UA), multi=True),
    html.Div(id="kpis", className="kpis"),
    dcc.RadioItems(id="metric", options=METRICS, value="revenue", inline=True),
    dcc.Graph(id="by-day"),
])


@app.callback(Output("kpis", "children"), Input("days", "value"))
def update_kpis(days):
    print("  update_kpis")
    return kpi_cards(calc_kpis(choose(days)))


@app.callback(Output("by-day", "figure"), Input("days", "value"), Input("metric", "value"))
def update_by_day(days, metric):
    print("  update_by_day:", metric)
    return day_figure(group_by_day(choose(days)), metric)


if __name__ == "__main__":
    app.run(debug=True)
