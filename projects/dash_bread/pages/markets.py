"""Ринки WFP. Кожна точка відповідає одній парі координат."""
import json
from pathlib import Path

import dash
import dash_leaflet as dl
import pandas as pd
from dash import Input, Output, callback, dcc, html

import data

dash.register_page(__name__, path="/map", name="Карта України", order=2)

LOW, HIGH, SAME, SHARED = "#006b68", "#b84914", "#536578", "#6844a3"
LEGEND = [(LOW, "Нижче медіани"), (HIGH, "Вище медіани"),
          (SAME, "На рівні медіани"), (SHARED, "Кілька ринків в одній точці")]

BORDER = json.loads((Path(__file__).resolve().parents[1] / "ukraine.geojson").read_text(encoding="utf-8"))

layout = html.Main([
    html.H2(id="map-title"),
    html.Div([
        html.Div([html.Label("Місяць спостереження", htmlFor="map-date"),
                  dcc.Dropdown(id="map-date", clearable=False)], className="control"),
        dcc.Link("Змінити товар, одиницю або роки →", href="/"),
    ], className="controls"),
    html.P(id="map-summary", role="status"),
    html.Div([html.Span([html.I(style={"background": c}), label])
              for c, label in LEGEND], className="market-key"),
    html.Div([
        dl.Map([
            dl.GeoJSON(data=BORDER, interactive=False,
                       style={"fillColor": "#ffffff", "fillOpacity": 0.95,
                              "color": "#658290", "weight": 1.5}),
            dl.LayerGroup(id="market-points"),
        ], center=[48.5, 31.2], bounds=[[44.2, 22], [52.5, 40.3]], zoomSnap=0.1, scrollWheelZoom=False,
            style={"height": "clamp(340px, 56vh, 600px)", "width": "100%"}),
        html.Div(id="market-table", className="market-list"),
    ], className="market-grid"),
    html.P("Δ — зміна ціни проти попереднього календарного місяця в межах вибраних років, у тих самих одиницях. "
           "0,00 — ціна та сама. Прочерк — немає пари для порівняння."),
    html.P("Натисніть точку, щоб прочитати ціну. Назви ринків наведено за WFP. "
           "Якщо точки немає, це не означає нульову ціну. "
           "Контур України з Кримом · Natural Earth, 1:50 млн."),
])


def selected_rows(selection):
    return data.select_prices(selection["commodity"], selection["unit"], selection["years"])


@callback(Output("map-date", "options"), Output("map-date", "value"),
          Input("selection", "data"))
def available_dates(selection):
    dates = selected_rows(selection)["date"].drop_duplicates().sort_values(ascending=False)
    options = [{"label": d.strftime("%m.%Y"), "value": d.date().isoformat()} for d in dates]
    return options, options[0]["value"] if options else None


def money(value):
    return f"{value:.2f}".replace(".", ",")


def with_changes(rows, day):
    """One product and unit, one quote per WFP market per calendar month."""
    current = rows.loc[rows.date.dt.strftime("%Y-%m-%d") == day].copy()
    if current.empty:
        return current
    month = current.date.iloc[0].to_period("M")
    previous = rows.loc[rows.date.dt.to_period("M") == month - 1]
    baseline = current.market.map(previous.set_index("market").price)
    current["change"] = (current.price - baseline).round(2)
    return current


def delta(value):
    if pd.isna(value):
        return "—"
    return ("+" if value > 0 else "") + money(value)


@callback(Output("market-points", "children"), Output("map-title", "children"),
          Output("map-summary", "children"), Output("market-table", "children"),
          Input("map-date", "value"), Input("selection", "data"))
def show_markets(day, selection):
    product, unit = selection["commodity"], selection["unit"]
    label = data.UNITS_UA.get(unit, unit)
    title = f"{data.NAMES_UA.get(product, product)} · грн/{label}"
    rows = selected_rows(selection)
    rows = with_changes(rows, day).sort_values("price", ascending=False)
    if rows.empty:
        return [], title, "Немає цін за цей період. Змініть фільтри на сторінці «Огляд».", []
    median = rows.price.median()
    # Повертаємо координати за індексом оригінального рядка, без JOIN за назвою.
    coords = data.load_prices().loc[rows.index, ["latitude", "longitude"]]
    points = []
    for (lat, lon), group in rows.join(coords).groupby(["latitude", "longitude"]):
        price = group.price.iloc[0]
        if len(group) > 1:
            color = SHARED
        elif price == median:
            color = SAME
        else:
            color = HIGH if price > median else LOW
        names = " · ".join(group.market)
        details = []
        for r in group.itertuples():
            change = "немає пари" if pd.isna(r.change) else f"Δ {delta(r.change)} грн/{label}"
            details.append(html.Div(f"{r.market} — {money(r.price)} грн/{label} ({change})"))
        points.append(dl.CircleMarker(
            id={"type": "site", "day": day, "lat": lat, "lon": lon},
            center=[lat, lon], radius=9, color="white", weight=2,
            fillColor=color, fillOpacity=1,
            children=[dl.Tooltip(names), dl.Popup(html.Div(details))],
        ))
    summary = (f"Ринків: {rows.market.nunique()} · Точок: {len(points)} · "
               f"Медіана: {money(median)} грн/{label}")
    table = html.Table([
        html.Thead(html.Tr([html.Th("Ринок WFP"), html.Th(f"грн/{label}"), html.Th(f"Δ грн/{label}")])),
        html.Tbody([html.Tr([html.Td(r.market), html.Td(money(r.price)), html.Td(delta(r.change))])
                    for r in rows.itertuples()]),
    ])
    return points, title + rows.date.iloc[0].strftime(" · %m.%Y"), summary, table
