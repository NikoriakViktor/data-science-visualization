"""Фігури Plotly для дашборду. Стиль SWD: сірий контекст, один акцентний колір, заголовок-висновок."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

import data

ACCENT = "#eb6834"   # той самий помаранчевий, що й у ноутбуці 2
ACCENT_TEXT = "#b84a1c"  # темніший відтінок для тексту: контраст з білим ≥ 4.5 : 1
GREY = "#c8c8c8"
TEXT = "#52514e"


def _style(fig: go.Figure, title: str) -> go.Figure:
    fig.update_layout(
        template="simple_white",
        title={"text": title, "x": 0, "xanchor": "left", "font": {"size": 17}},
        font={"family": "system-ui, sans-serif", "color": TEXT},
        margin={"l": 10, "r": 30, "t": 60, "b": 10},
        showlegend=False,
    )
    return fig


def empty_figure(message: str) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=message, showarrow=False, font={"size": 15, "color": TEXT})
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return _style(fig, "")


def trend_figure(prices: pd.DataFrame, commodity: str, unit: str) -> go.Figure:
    """Сірі лінії ринків + помаранчева медіана; заголовок рахується з даних."""
    if prices.empty:
        return empty_figure("Немає цін для цього вибору")
    median = data.median_by_month(prices)
    first, last = median.iloc[0], median.iloc[-1]
    ratio = last["price"] / first["price"]
    name, u = data.label(commodity), data.unit_label(unit)
    title = (f"{name}: медіана {last['price']:.2f} грн/{u} — "
             f"у {ratio:.1f} раза більше, ніж у {first['date']:%m.%Y}")

    # render_mode="svg": інакше при >1000 рядків px малює WebGL-шаром ПОВЕРХ медіани
    fig = px.line(prices, x="date", y="price", line_group="market", hover_name="market",
                  color_discrete_sequence=[GREY], render_mode="svg")
    fig.update_traces(line={"width": 1},
                      hovertemplate="%{hovertext}<br>%{x|%m.%Y}: %{y:.2f} грн<extra></extra>")
    fig.add_scatter(x=median["date"], y=median["price"], mode="lines", name="медіана",
                    line={"color": ACCENT, "width": 3},
                    hovertemplate="медіана<br>%{x|%m.%Y}: %{y:.2f} грн<extra></extra>")
    fig.add_annotation(x=last["date"], y=last["price"], text=f"медіана {last['price']:.2f}",
                       showarrow=False, xanchor="left", xshift=6, font={"color": ACCENT_TEXT})
    fig.update_xaxes(title=None)
    fig.update_yaxes(title=f"грн за {u}")
    fig.update_layout(hovermode="closest")
    return _style(fig, title)


def market_bar_figure(prices: pd.DataFrame, commodity: str, unit: str) -> go.Figure:
    """Ціни на останню дату по ринках; найдорожчий — акцентом, решта сірі."""
    if prices.empty:
        return empty_figure("Немає цін для цього вибору")
    latest = data.latest_by_market(prices)
    top = latest.iloc[-1]
    median = latest["price"].median()
    u = data.unit_label(unit)
    title = (f"Найдорожче — {top['market']}: {top['price']:.2f} грн/{u}, "
             f"на {(top['price'] / median - 1) * 100:.0f}% вище медіани ({top['date']:%m.%Y})")
    colors = [ACCENT if m == top["market"] else GREY for m in latest["market"]]
    fig = px.bar(latest, x="price", y="market", orientation="h")
    fig.update_traces(marker_color=colors, hovertemplate="%{y}: %{x:.2f} грн<extra></extra>")
    fig.add_vline(x=median, line_dash="dot", line_color=TEXT, line_width=1.5, opacity=0.8,
                  annotation_text=f"медіана {median:.2f}", annotation_position="bottom right")
    fig.update_xaxes(title=f"грн за {u}")
    fig.update_yaxes(title=None)
    return _style(fig, title).update_layout(height=max(420, 22 * len(latest)))


def rate_figure(both: pd.DataFrame, commodity: str) -> go.Figure:
    """Ціна й курс на одній осі як індекси (перший місяць = 100), а не на двох осях."""
    if both.empty:
        return empty_figure("Немає спільних місяців цін і курсу")
    start, end = both.iloc[0], both.iloc[-1]
    name = data.label(commodity)
    title = (f"Ціна «{name}» з {start['date']:%m.%Y} зросла у {end['ціна'] / 100:.1f} раза, "
             f"курс долара — у {end['курс'] / 100:.1f} раза")
    long = both.melt(id_vars="date", value_vars=["ціна", "курс"], var_name="ряд", value_name="індекс")
    fig = px.line(long, x="date", y="індекс", color="ряд",
                  color_discrete_map={"ціна": ACCENT, "курс": GREY})
    fig.update_traces(hovertemplate="%{x|%m.%Y}: %{y:.0f}<extra></extra>")
    for _, row in long.groupby("ряд").tail(1).iterrows():
        fig.add_annotation(x=row["date"], y=row["індекс"], text=f"{row['ряд']} {row['індекс']:.0f}",
                           showarrow=False, xanchor="left", xshift=6,
                           font={"color": ACCENT_TEXT if row["ряд"] == "ціна" else TEXT})
    fig.add_hline(y=100, line_color=GREY, line_dash="dot")
    fig.update_xaxes(title=None)
    fig.update_yaxes(title=f"індекс, {start['date']:%m.%Y} = 100")
    return _style(fig, title)
