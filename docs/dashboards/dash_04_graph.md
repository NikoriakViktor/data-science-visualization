# Графік Plotly у Dash через dcc.Graph

Урок 4/12 · [Підготовка](dash.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

У папці проєкту виконай `python step_04_figure.py`.

## Крок 4. Графік Plotly у `dcc.Graph` { #step-4 }

— Графік є! — Соломія показала Анні ноутбук.

— А де його побачить Марта?

У браузері під заголовком було порожньо.

— Я знаю, що малювати, а куди це вставляти? У мене ж у коді вже є фігура.

Анна витягла фотографію з рамки.

— Що залишиться на стіні, якщо завтра зміниш фото?

— Рамка. На сторінці лишу місце для графіка, а всередину передам фігуру.

— Рамкою в Dash буде **`dcc.Graph`**. Фігура потрапить у його властивість **`figure`**.

Соломія вирішила перевірити це на іншому товарі. Чи можна замінити лінію хліба лінією молока, не чіпаючи макета?

`dcc.Graph` показує фігуру Plotly — об'єкт `plotly.graph_objects.Figure`. Найшвидше її отримати через **Plotly Express** (`px.line`, `px.bar`): одна функція — готовий графік із hover і zoom. Але графік «з коробки» — дослідницький: блакитна лінія на сірому тлі, підписи осей `date` і `price`, заголовок-опис. Для Марти Петрівни його треба довести до пояснювального, за тими самими [принципами SWD](../intro_pandas.md#swd), що й у ноутбуці 2.

Спершу дві функції `data.py`, на яких стоїть увесь дашборд: ціни одного товару в одній одиниці і медіана по ринках на кожну дату. Медіана, а не середнє: один ринок із дивною ціною (на кроці 5 побачимо такий для цукру у 2022 році) її майже не зсуває.

**Наївна спроба.** Спершу Анна рахувала середнє, бо воно перше спадає на думку. Тарас, який сам збирає ці ціни, питає: «А якщо один ринок надіслав дивну ціну — твоє середнє це помітить?» Анна перевіряє на цукрі у квітні 2022:

```python
sugar = data.select_prices("Sugar", "KG")
april = sugar[sugar["date"] == "2022-04-15"]["price"]
print(f"ринків: {len(april)}, середнє: {april.mean():.2f}, медіана: {april.median():.2f}, максимум: {april.max():.2f}")
```

```text
ринків: 21, середнє: 29.50, медіана: 27.74, максимум: 64.69
```

Один ринок (Херсон, 64,69 грн/кг) підняв середнє на 1,76 грн, тобто на 6 %, — і на графіку це виглядало б як подорожчання цукру по всій країні. Медіана лишилась там, де ціни 20 інших ринків.

```python title="data.py — вибірка й медіана"
def select_prices(commodity: str, unit: str, years: list[int] | None = None) -> pd.DataFrame:
    """Ціни одного товару в одній одиниці по всіх ринках: date, market, price."""
    df = load_prices()
    mask = (df["commodity"] == commodity) & (df["unit"] == unit)
    if years:
        mask &= df["date"].dt.year.between(years[0], years[1])
    return df.loc[mask, ["date", "market", "price"]].sort_values(["date", "market"])


def median_by_month(prices: pd.DataFrame) -> pd.DataFrame:
    """Медіана по ринках на кожну дату: стійка до одного «дивного» ринку."""
    return prices.groupby("date", as_index=False)["price"].median()
```

Тепер сама фігура. Кожен рядок налаштування — окреме рішення:

```python title="figures.py — графік динаміки"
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
```

| Налаштування | Що дає |
|---|---|
| `line_group="market"`, `color_discrete_sequence=[GREY]` | 22–27 тонких сірих ліній — контекст: ринки, а не головна історія |
| `fig.add_scatter(...)` з `ACCENT` | одна помаранчева лінія медіани — те, куди дивитись |
| `hovertemplate=...<extra></extra>` | підказка «Kharkiv / 08.2026: 56.07 грн» без зайвого блоку з назвою трасу |
| `add_annotation` | підпис прямо біля кінця лінії замість легенди |
| `template="simple_white"`, `showlegend=False` | без сірого тла й сітки |
| `title` з f-рядка | заголовок-висновок рахується з даних і не збреше, коли дані оновляться |

🤔 **Як думаєш:** у `trend_figure` сірі лінії ринків малює `px.line`, а помаранчеву медіану додає `fig.add_scatter` **після** них. Де опиниться медіана на графіку цукру (3295 рядків)?

1. Зверху — що додано пізніше, те й малюється поверх.
2. Під сірими лініями.
3. Залежить від того, скільки рядків у таблиці.

Крок 4 показує обидві фігури поруч — «до» і «після»:

```python title="step_04_figure.py"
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
```

![Крок 4: угорі — стандартний Plotly Express (блакитна лінія, сірий фон, підписи date і price), унизу — сірі лінії ринків, помаранчева медіана і заголовок «Хліб (борошно 1 ґатунку): медіана 55.82 грн/кг — у 3.2 раза більше, ніж у 12.2018»](img/dash_step_04_figure.png)

Перша відповідь для Марти Петрівни вже є: **хліб з борошна першого ґатунку за неповні 8 років подорожчав у 3,2 раза — з 17,52 до 55,82 грн/кг (медіана по ринках, серпень 2026)**.

!!! warning "Типова помилка: акцентна лінія ховається під сірими"
    Plotly Express сам вирішує, чим малювати: якщо в таблиці понад 1000 рядків, `px.line` створює трасу `scattergl` (WebGL), а не `scatter` (SVG). WebGL-шар браузер кладе **поверх** SVG — і помаранчева медіана, додана через `add_scatter`, опиняється під сірими лініями, хоч додана останньою. Перевірка на цукрі (3295 рядків):

    ```python
    import plotly.express as px
    print(px.line(prices, x="date", y="price", line_group="market").data[0].type)
    ```

    ```text
    scattergl
    ```

    Так виглядав графік цукру до виправлення — медіану майже не видно:

    ![Графік цукру, де помаранчева медіана схована під сірими лініями ринків](img/dash_problem_webgl.png)

    Виправлення — `render_mode="svg"` у `px.line`: усі траси стають SVG, і порядок малювання знову відповідає порядку додавання. Для 27 ліній по 150 точок SVG працює без гальм; WebGL потрібен на десятках тисяч точок.

??? success "Перевір себе"

    Правильні 2 і 3 разом: без `render_mode="svg"` на понад 1000 рядках `px.line` створює трасу `scattergl`, а WebGL-шар лягає поверх SVG — медіана опиняється під сірими лініями. На маленькій таблиці траса була б `scatter`, і медіана лежала б зверху. Навіть хліб за замовчуванням (2142 рядки) потрапляє в `scattergl`, тому `render_mode="svg"` стоїть у `trend_figure` завжди.

Більше про налаштування фігур: [Plotly — Styling Plotly Express](https://plotly.com/python/styling-plotly-express/), [hover text](https://plotly.com/python/hover-text-and-formatting/), [text and annotations](https://plotly.com/python/text-and-annotations/).

---

**Перевір самостійно.** Зміни заголовок у фігурі Plotly та знайди його у браузері. Розрізни об’єкт figure і компонент, який його показує.

← [3. Як завантажувати дані CSV у Dash](dash_03_data.md) · [5. Перший callback у Dash. Input та Output](dash_05_callback.md) →
