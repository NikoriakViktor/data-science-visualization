"""Графіки Plotly для дашборда: сірий контекст і один акцентний колір, як у книзі."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

ACCENT = "#d46b2b"  # помаранчевий «хліба» з розділу Matplotlib, трохи темніший: контраст 3,5 : 1 з білим
GREY = "#c8c8c8"


def _clean(fig: go.Figure) -> go.Figure:
    """Прибирає зайве: легенду, сітку по x, великі поля."""
    fig.update_layout(
        showlegend=False,
        margin=dict(l=10, r=10, t=60, b=10),
        plot_bgcolor="white",
        title_font_size=16,
    )
    fig.update_xaxes(showgrid=False, title=None)
    fig.update_yaxes(gridcolor="#eeeeee")
    return fig


def trend_chart(by_oblast: pd.DataFrame, mean: pd.DataFrame, unit: str) -> go.Figure:
    """Сірі лінії областей і помаранчева середня: видно і загальний рух, і розкид."""
    start, end = mean["price"].iloc[0], mean["price"].iloc[-1]
    verb = "зросла" if end >= start else "знизилась"
    title = (
        f"Середня ціна {verb} з {start:.0f} до {end:.0f} грн/{unit} "
        f"(×{end / start:.1f})".replace(".", ",")
    )
    fig = px.line(by_oblast, x="date", y="price", line_group="oblast", title=title,
                  hover_name="oblast", labels={"price": f"грн/{unit}", "date": ""})
    fig.update_traces(line=dict(color=GREY, width=1))
    fig.add_scatter(x=mean["date"], y=mean["price"], mode="lines", name="середня",
                    line=dict(color=ACCENT, width=3), hovertemplate="%{y:.2f} грн")
    return _clean(fig)


def change_chart(table: pd.DataFrame, years: tuple[int, int], top: int = 3) -> go.Figure:
    """Зміна ціни за областями: перші top областей — акцентом, решта — сірим."""
    leader = table.iloc[0]
    lead = "Найшвидше дорожчало" if leader["change_pct"] > 0 else "Скрізь подешевшало, найменше"
    title = (
        f"{lead} — {leader['oblast']}: "
        f"{leader['change_pct']:+.1f}% за {years[0]}–{years[1]}".replace(".", ",")
    )
    colors = [ACCENT if i < top else GREY for i in range(len(table))]
    fig = px.bar(table, x="change_pct", y="oblast", orientation="h", title=title,
                 labels={"change_pct": "зміна, %", "oblast": ""},
                 custom_data=["price_first", "price_last"])
    fig.update_traces(
        marker_color=colors,
        texttemplate="%{x:+.0f}%",
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}: %{x:.1f}%<br>%{customdata[0]:.2f} → %{customdata[1]:.2f} грн",
    )
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(height=max(300, 24 * len(table) + 100))
    return _clean(fig)
