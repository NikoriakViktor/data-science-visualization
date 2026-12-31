# Графіки Plotly у Streamlit

Урок 6/13 · [Підготовка](streamlit.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

У папці проєкту виконай `streamlit run step_06_charts.py`.

## Крок 6. Графіки Plotly { #step-6 }

— Я написала «Де найбільше подорожчав хліб».

— А якщо Марта вибере олію?

Соломія повернулася до фільтра. Змінила товар, потім роки. Тепер у неї була проста перевірка для кожного графіка. Зроби знімок без бічної панелі. Чи зрозуміло, що порівнюють, за який час і в яких одиницях?

Дві відповіді на два питання: «як рухалась ціна» (лінія) і «де найбільше зростання» (стовпчики). Графіки — у `charts.py`, у стилі книги: сірий контекст, один акцентний колір, **заголовок — висновок**, а не опис.

```python
# charts.py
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
```

Заголовки рахуються з даних: обери олію — і заголовок сам скаже, де зростання найбільше для олії. Акцент — три лідери, бо Марті Петрівні треба кілька напрямків для вантажівки, а не один.

Нове порівняно з кроком 5 — два виклики `st.plotly_chart` і підпис про області без даних:

```python
# step_06_charts.py — графіки Plotly: динаміка ціни й області
# ...
trend = trend_chart(monthly_by_oblast(filtered), monthly_mean(filtered), unit)
st.plotly_chart(trend, alt=trend.layout.title.text)

bars = change_chart(table, years)
st.plotly_chart(bars, alt=bars.layout.title.text)
if missing := missing_oblasts(filtered, table):
    st.caption("Без даних за обидва роки, тому не в порівнянні: " + ", ".join(missing) + ".")
```

![Крок 6: лінія «Середня ціна зросла з 22 до 48 грн/кг (×2,2)» і стовпчики, де три лідери помаранчеві](img/st_06_charts.png)

- `st.plotly_chart` малює звичайну фігуру Plotly з розділу 3 — з підказками при наведенні, зумом і збереженням у PNG. Ширина за замовчуванням — на всю колонку.
- `alt=` — назва графіка для екранного читача. Передаємо той самий заголовок-висновок.
- Лінія порівнює **місяці** (січень 2021 → грудень 2025), а KPI — **середні за рік**. Тому «×2,2» на лінії і «+93,6 %» на картці — різні числа, і обидва правильні.

Інші способи малювати (вбудовані `st.line_chart`, Matplotlib, Altair) — у довіднику, розділ [«Дані й графіки»](../reference/streamlit.md#data).

---

---

**Перевір самостійно.** Заміни хліб на олію. Перевір, чи змінилися назва товару, одиниця виміру й підказка на графіку разом із даними.

← [5. Картки KPI та зміна ціни зі st.metric](streamlit_05_kpi.md) · [7. Таблиця Streamlit і завантаження CSV](streamlit_07_csv.md) →
