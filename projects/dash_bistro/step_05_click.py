"""Крок 5. Графік як кнопка: клік по дню показує його чеки."""
from dash import Dash, Input, Output, dcc, html

from figures import bills_figure, day_figure
from pipeline import DAY_UA, enrich_all, group_by_day, load_orders

rich = enrich_all(load_orders())


def clicked_day(click):
    """clickData → код дня. До першого кліку Dash передає None."""
    return click["points"][0]["customdata"] if click else None


app = Dash(__name__)
app.layout = html.Div([
    html.H1("Bistro Analytics"),
    dcc.Graph(id="by-day"),
    dcc.Graph(id="bills"),
])


@app.callback(
    Output("by-day", "figure"),
    Output("bills", "figure"),
    Input("by-day", "clickData"),
)
def show_day(click):
    day = clicked_day(click)
    bills = [o.total_bill for o in rich if day in (None, o.day)]
    title = f"{DAY_UA[day] if day else 'Усі дні'}, чеків: {len(bills)}"
    return day_figure(group_by_day(rich), selected=day), bills_figure(bills, title)


if __name__ == "__main__":
    app.run(debug=True)
