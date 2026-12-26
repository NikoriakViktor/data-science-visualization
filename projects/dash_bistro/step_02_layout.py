"""Крок 2. Layout: числа й графік, поки що нерухомі."""
from dash import Dash, dcc, html

from components import kpi_cards
from figures import day_figure
from pipeline import calc_kpis, enrich_all, group_by_day, load_orders

rich = enrich_all(load_orders())

app = Dash(__name__)
app.layout = html.Div([
    html.H1("Bistro Analytics"),
    html.Div(kpi_cards(calc_kpis(rich)), className="kpis"),
    dcc.Graph(figure=day_figure(group_by_day(rich))),
])

if __name__ == "__main__":
    app.run(debug=True)
