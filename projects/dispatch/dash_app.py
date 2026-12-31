from dash import Dash, Input, Output, dcc, html
from report import DATES, TIMES, PLACES, MODES, labels, view

app = Dash(__name__, title="Хлібний кошик · Bread Basket")
app.layout = html.Main([
    html.Label("Мова / Language"),
    dcc.RadioItems(["UK", "EN"], "UK", id="language", inline=True),
    html.P(id="hint"),
    html.H1(id="title"),
    html.Div([
        html.Div([html.Label(id="date-label"), dcc.Dropdown(DATES, DATES[0], id="date", clearable=False)]),
        html.Div([html.Label(id="time-label"), dcc.Dropdown(TIMES, "10:00", id="time", clearable=False)]),
        html.Div([html.Label(id="place-label"), dcc.Dropdown(options=[{"label": labels("UK")[p], "value": p} for p in PLACES], id="place", value="all", clearable=False)]),
    ], style={"display": "grid", "gridTemplateColumns": "repeat(auto-fit,minmax(170px,1fr))", "gap": 16}),
    html.H3(id="mode-label"),
    dcc.RadioItems(options=[{"label": labels("UK")[m], "value": m} for m in MODES], id="mode", value="known"),
    html.Section(id="result", **{"aria-live": "polite"}),
], style={"maxWidth": 800, "margin": "4vh auto", "padding": 18,
          "fontFamily": "system-ui, sans-serif", "color": "#183854", "lineHeight": 1.6})


@app.callback(
    Output("hint", "children"), Output("title", "children"),
    Output("date-label", "children"), Output("time-label", "children"),
    Output("place-label", "children"), Output("mode-label", "children"),
    Output("place", "options"), Output("mode", "options"), Input("language", "value")
)
def translate(language):
    text = labels(language)
    return (text["hint"], text["title"], text["date"], text["time"],
            text["place"], text["mode"],
            [{"label": text[p], "value": p} for p in PLACES],
            [{"label": text[m], "value": m} for m in MODES])


@app.callback(
    Output("result", "children"), Input("language", "value"),
    Input("date", "value"), Input("time", "value"),
    Input("place", "value"), Input("mode", "value")
)
def render(language, day, cutoff, place, mode):
    title, metrics, message = view(language, day, cutoff, place, mode)
    cards = [html.Div([html.Small(label), html.H2(value, style={"margin": 0})],
                      style={"flex": "1 0 170px", "padding": 16, "background": "#edf5fa"})
             for label, value in metrics or []]
    return [html.H3(title), html.Div(cards, style={"display": "flex", "flexWrap": "wrap", "gap": 10}),
            html.P(message, style={"borderLeft": "5px solid #d47a25", "paddingLeft": 12})]


if __name__ == "__main__":
    app.run()
