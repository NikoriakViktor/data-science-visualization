"""Невеликі шматки інтерфейсу, які повторюються: KPI-картки."""
from dash import html

import data


def kpi_card(title: str, value: str, note: str, accent: bool = False) -> html.Div:
    return html.Div(className="kpi kpi-accent" if accent else "kpi", children=[
        html.Div(title, className="kpi-title"),
        html.Div(value, className="kpi-value"),
        html.Div(note, className="kpi-note"),
    ])


def kpi_cards(prices, unit: str) -> list:
    """Чотири картки з data.kpis(); якщо даних немає — одна картка-підказка."""
    k = data.kpis(prices)
    if not k:
        return [kpi_card("Немає даних", "—", "зміни товар або роки")]
    u = data.unit_label(unit)
    change = "—" if k["change_pct"] is None else f"{k['change_pct']:+.1f}%"
    return [
        kpi_card("Медіана по ринках", f"{k['median']:.2f} грн", f"за {u}, {k['date']:%m.%Y}"),
        kpi_card("За рік", change, "зміна медіани"),
        kpi_card("Найдорожче", k["top_market"], f"{k['top_price']:.2f} грн/{u}", accent=True),
        kpi_card("Ринків у даних", str(k["markets"]), "на останню дату"),
    ]
