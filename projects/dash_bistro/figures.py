"""Графіки Plotly. Лише малюють: числа рахує pipeline.py."""
import plotly.graph_objects as go

ACCENT, GREY, TEXT = "#eb6834", "#c8c8c8", "#52514e"
METRICS = {"revenue": "Виручка, $", "orders": "Чеків", "avg_bill": "Середній чек, $"}


def day_figure(by_day: list[dict], metric: str = "revenue", selected: str | None = None) -> go.Figure:
    """Стовпчик на день. Обраний день (або найбільший) — кольором, решта сірі."""
    rows = sorted(by_day, key=lambda r: r[metric], reverse=True)
    accent = selected or (rows[0]["day"] if rows else None)
    fig = go.Figure(go.Bar(
        x=[r["day_ua"] for r in rows],
        y=[r[metric] for r in rows],
        customdata=[r["day"] for r in rows],          # код дня: він повернеться з кліком
        marker_color=[ACCENT if r["day"] == accent else GREY for r in rows],
        text=[f"{r[metric]:,.0f}" for r in rows],
        hovertemplate="%{x}: %{y:,.2f}<extra></extra>",
    ))
    return _style(fig, f"{METRICS[metric]} за днями")


def bills_figure(bills: list[float], title: str) -> go.Figure:
    """Скільки чеків якої суми."""
    fig = go.Figure(go.Histogram(x=bills, xbins={"start": 0, "end": 60, "size": 5}, marker_color=ACCENT))
    fig.update_layout(bargap=0.05, xaxis_title="сума чека, $", yaxis_title="чеків")
    return _style(fig, title)


def _style(fig: go.Figure, title: str) -> go.Figure:
    return fig.update_layout(
        template="simple_white", title=title, height=340,
        font={"family": "system-ui, sans-serif", "color": TEXT},
        margin={"l": 10, "r": 10, "t": 50, "b": 10},
    )
