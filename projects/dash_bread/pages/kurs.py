"""Сторінка «Ціни і курс»: той самий товар, що обрано на «Огляді», проти курсу UAH/USD."""
import dash
from dash import Input, Output, callback, dcc, html

import data
import figures

dash.register_page(__name__, path="/kurs", name="Ціни і курс", order=1)

layout = html.Div([
    html.P(
        "Тарас каже: «Та це все курс долара!» Перевіряємо: ціна й курс зведені до індексу "
        "(перший спільний місяць = 100) на одній осі — без другої осі, яку легко «підкрутити».",
        className="lead",
    ),
    html.P(id="rate-note", className="note"),
    dcc.Graph(id="rate-graph", config={"displayModeBar": False}),
])


@callback(
    Output("rate-graph", "figure"),
    Output("rate-note", "children"),
    Input("selection", "data"),
)
def update_rate(selection):
    both = data.price_vs_rate(selection["commodity"], selection["unit"])
    note = (f"Товар: {data.label(selection['commodity'])}, {data.unit_label(selection['unit'])}. "
            f"Спільних місяців цін і курсу: {len(both)}. Змінити товар — на сторінці «Огляд».")
    return figures.rate_figure(both, selection["commodity"]), note
