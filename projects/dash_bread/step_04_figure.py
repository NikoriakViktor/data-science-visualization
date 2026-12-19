"""Крок 4. Перший графік Plotly Express у dcc.Graph: спершу «як є», потім налаштований."""
import plotly.express as px
from dash import Dash, dcc, html

import data
import figures

prices = data.select_prices(data.DEFAULT_COMMODITY, data.DEFAULT_UNIT)


def plain_figure(prices):
    """Графік «з коробки»: одна лінія медіани, стандартний шаблон і заголовок-опис."""
    median = data.median_by_month(prices)
    return px.line(median, x="date", y="price", title="Ціна хліба по місяцях")


app = Dash(__name__)

app.layout = html.Div([
    html.H1("Хлібний кошик: ціни на хліб"),
    html.H3("До: налаштування за замовчуванням"),
    dcc.Graph(id="plain", figure=plain_figure(prices)),
    html.H3("Після: сірий контекст, один акцент, заголовок-висновок"),
    dcc.Graph(id="trend",
              figure=figures.trend_figure(prices, data.DEFAULT_COMMODITY, data.DEFAULT_UNIT)),
])

if __name__ == "__main__":
    app.run(debug=True)
