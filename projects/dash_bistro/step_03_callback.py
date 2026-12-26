"""Крок 3. Перший callback: обрала дні — змінилися числа й графік."""
from dash import Dash, Input, Output, dcc, html

from components import DAY_OPTIONS, kpi_cards
from figures import day_figure
from pipeline import DAY_UA, calc_kpis, enrich_all, group_by_day, load_orders

print("▶ файл виконано")
rich = enrich_all(load_orders())

app = Dash(__name__)
app.layout = html.Div([
    html.H1("Bistro Analytics"),
    dcc.Dropdown(id="days", options=DAY_OPTIONS, value=list(DAY_UA), multi=True),
    html.Div(id="kpis", className="kpis"),
    dcc.Graph(id="by-day"),
])


@app.callback(
    Output("kpis", "children"),
    Output("by-day", "figure"),
    Input("days", "value"),
)
def update(days):
    print("  update:", days)
    chosen = [o for o in rich if o.day in (days or [])]
    return kpi_cards(calc_kpis(chosen)), day_figure(group_by_day(chosen))


if __name__ == "__main__":
    app.run(debug=True)
