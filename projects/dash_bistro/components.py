"""Шматки сторінки, які повторюються."""
from dash import html

from pipeline import DAY_UA

DAY_OPTIONS = [{"label": name, "value": code} for code, name in DAY_UA.items()]
DROPDOWN_LABELS = {"selected_count": "обрано: {num_selected}", "select_all": "Усі", "deselect_all": "Жодного", "search": "Пошук"}


def kpi_cards(kpis: dict) -> list:
    values = [
        ("Виручка", f"${kpis['revenue']:,.0f}"),
        ("Чайові", f"${kpis['tips']:,.0f}"),
        ("Середній чек", f"${kpis['avg_bill']:.2f}"),
        ("Чеків", str(kpis["count"])),
    ]
    return [html.Div([html.Small(name), html.Strong(value)], className="kpi") for name, value in values]
