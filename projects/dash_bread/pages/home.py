"""Сторінка «Огляд»: фільтри, KPI-картки й дві вкладки — динаміка і ринки."""
import dash
from dash import Input, Output, State, callback, dcc, html
from dash.exceptions import PreventUpdate

import components
import data
import figures

dash.register_page(__name__, path="/", name="Огляд", order=0)

FIRST_YEAR, LAST_YEAR = data.year_bounds()


def controls() -> html.Div:
    return html.Div(
        className="controls",
        children=[
            html.Div([
                html.Label("Товар", htmlFor="commodity"),
                dcc.Dropdown(id="commodity", options=data.commodity_options(),
                             value=data.DEFAULT_COMMODITY, clearable=False, persistence=True),
            ], className="control control-wide"),
            html.Div([
                html.Label("Одиниця", htmlFor="unit"),
                dcc.Dropdown(id="unit", options=data.units_for(data.DEFAULT_COMMODITY),
                             value=data.DEFAULT_UNIT, clearable=False),
            ], className="control"),
            html.Div([
                html.Label("Роки", htmlFor="years"),
                dcc.RangeSlider(id="years", min=FIRST_YEAR, max=LAST_YEAR, step=1,
                                value=[FIRST_YEAR, LAST_YEAR], persistence=True,
                                marks={y: str(y) for y in range(FIRST_YEAR, LAST_YEAR + 1, 2)}),
            ], className="control control-wide"),
            html.Button("Показати", id="show", n_clicks=0, className="button"),
        ],
    )


layout = html.Div([
    controls(),
    html.Div(id="kpis", className="kpis"),
    dcc.Tabs(id="tabs", value="trend", children=[
        dcc.Tab(label="Динаміка цін", value="trend"),
        dcc.Tab(label="Ринки зараз", value="markets"),
    ]),
    dcc.Loading(dcc.Graph(id="main-graph", config={"displayModeBar": False})),
])


# --- чисті функції: їх викликають callbacks і тести ---------------------------------

def kpi_cards(selection: dict) -> list:
    prices = data.select_prices(selection["commodity"], selection["unit"], selection["years"])
    return components.kpi_cards(prices, selection["unit"])


def tab_figure(tab: str, selection: dict):
    prices = data.select_prices(selection["commodity"], selection["unit"], selection["years"])
    if tab == "markets":
        return figures.market_bar_figure(prices, selection["commodity"], selection["unit"])
    return figures.trend_figure(prices, selection["commodity"], selection["unit"])


# --- callbacks ----------------------------------------------------------------------

@callback(
    Output("unit", "options"),
    Output("unit", "value"),
    Input("commodity", "value"),
    State("unit", "value"),
)
def update_units(commodity, current_unit):
    units = data.units_for(commodity)
    return units, current_unit if current_unit in units else units[0]


@callback(
    Output("selection", "data"),
    Input("unit", "value"),            # товар → одиниця → Store: оновлюється одразу
    Input("show", "n_clicks"),         # роки — кнопкою
    State("commodity", "value"),
    State("years", "value"),
    prevent_initial_call=True,
)
def save_selection(unit, n_clicks, commodity, years):
    if not commodity or not unit:
        raise PreventUpdate
    return {"commodity": commodity, "unit": unit, "years": years}


@callback(Output("kpis", "children"), Input("selection", "data"))
def update_kpis(selection):
    return kpi_cards(selection)


@callback(Output("main-graph", "figure"), Input("tabs", "value"), Input("selection", "data"))
def update_graph(tab, selection):
    return tab_figure(tab, selection)
