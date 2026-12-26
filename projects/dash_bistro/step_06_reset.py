"""Крок 6. «Усі дні»: дві дії змінюють один вибір, і вибір має власне місце."""
from dash import Dash, Input, Output, ctx, dcc, html

from figures import bills_figure, day_figure
from pipeline import DAY_UA, enrich_all, group_by_day, load_orders

rich = enrich_all(load_orders())

app = Dash(__name__)
app.layout = html.Div([
    dcc.Store(id="day"),                              # обраний день; None — усі
    html.H1("Bistro Analytics"),
    html.Button("Усі дні", id="reset"),
    dcc.Graph(id="by-day"),
    dcc.Graph(id="bills"),
])


@app.callback(
    Output("day", "data"),
    Input("by-day", "clickData"),
    Input("reset", "n_clicks"),
    prevent_initial_call=True,
)
def choose_day(click, _):
    if ctx.triggered_id == "reset":
        return None
    return click["points"][0]["customdata"]


@app.callback(Output("by-day", "figure"), Output("bills", "figure"), Input("day", "data"))
def show_day(day):
    bills = [o.total_bill for o in rich if day in (None, o.day)]
    title = f"{DAY_UA[day] if day else 'Усі дні'}, чеків: {len(bills)}"
    return day_figure(group_by_day(rich), selected=day), bills_figure(bills, title)


if __name__ == "__main__":
    app.run(debug=True)
