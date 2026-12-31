# Ланцюжок callbacks і залежні фільтри Dash

Урок 7/12 · [Підготовка](dash.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

У папці проєкту виконай `python step_07_chain.py`.

## Крок 7. Ланцюжок callbacks { #step-7 }

— Спочатку намалюю графік, тоді оновлю список одиниць, — сказала Соломія.

— У Марти на екрані молоко в літрах. Вона вибирає хліб. Що піде на сервер, якщо ти вже кличеш функцію побудови графіка?

— Хліб і… літри. Обидва значення справді були на екрані. А я не знаю, чи вони хоч мить були правильні **разом**.

Анна прикрила долонею графік.

— Поки що заповни лише друге меню. Який вибір можна залишити?

— Якщо стара одиниця є в новому списку, залишу її. Якщо ні, виберу першу доступну. І вже цю пару передам графіку.

— Це **залежні фільтри**. У Dash зв’язок між виходом однієї функції та входом наступної утворює **ланцюжок callbacks**.

Соломія сама підготувала зворотну перевірку. Після хліба вибрала молоко. Кілограми лишилися. А от щойно вона повернула літри, з графіка зникли останні роки.

Марта Петрівна обирає молоко і дивується: «Чому графік починається з 2018 року? Молоко ж продавали й раніше». Анна дивиться в дані і питає себе: «У чому вимірювали молоко до 2018 року?»

У молока й сметани ціни є у двох одиницях: до 2017 року — за літр (`L`), з 2018 — за кілограм (`KG`). Змішати їх в одному графіку — та сама помилка, що й з хлібом у [розділі про National Average](../intro_pandas.md#national-average-після-2017-року). Тому додаємо меню одиниць, і його варіанти залежать від обраного товару:

```python title="data.py — одиниці товару"
def units_for(commodity: str) -> list[str]:
    """Одиниці, в яких є ціни цього товару (у молока й сметани їх дві)."""
    df = load_prices()
    return sorted(df.loc[df["commodity"] == commodity, "unit"].unique())
```

Виходить **ланцюжок**: товар → `update_units` → одиниця → `update_trend` → графік. Вихід першого callback (`unit.value`) — вхід другого, і Dash сам чекає, поки перший закінчить.

```python title="step_07_chain.py"
"""Крок 7. Ланцюжок callbacks: товар → доступні одиниці → графік."""
from dash import Dash, Input, Output, State, dcc, html

import data
import figures

data.load_prices()
FIRST_YEAR, LAST_YEAR = data.year_bounds()

app = Dash(__name__)

app.layout = html.Div([
    html.H1("Хлібний кошик: ціни на хліб"),
    html.Label("Товар", htmlFor="commodity"),
    dcc.Dropdown(id="commodity", options=data.commodity_options(),
                 value=data.DEFAULT_COMMODITY, clearable=False),
    html.Label("Одиниця", htmlFor="unit"),
    dcc.Dropdown(id="unit", clearable=False),       # options і value заповнить callback
    html.Label("Роки", htmlFor="years"),
    dcc.RangeSlider(id="years", min=FIRST_YEAR, max=LAST_YEAR, step=1,
                    value=[FIRST_YEAR, LAST_YEAR],
                    marks={y: str(y) for y in range(FIRST_YEAR, LAST_YEAR + 1, 2)}),
    html.Button("Показати", id="show", n_clicks=0),
    dcc.Graph(id="trend"),
])


@app.callback(
    Output("unit", "options"),
    Output("unit", "value"),
    Input("commodity", "value"),
    State("unit", "value"),
)
def update_units(commodity, current_unit):
    """Ланка 1: у молока є і KG, і L, у цукру — лише KG."""
    units = data.units_for(commodity)
    return units, current_unit if current_unit in units else units[0]


@app.callback(
    Output("trend", "figure"),
    Input("unit", "value"),            # ланка 2: спрацює ПІСЛЯ update_units
    Input("show", "n_clicks"),         # роки застосовуємо кнопкою
    State("commodity", "value"),
    State("years", "value"),
)
def update_trend(unit, n_clicks, commodity, years):
    prices = data.select_prices(commodity, unit, years)
    return figures.trend_figure(prices, commodity, unit)


if __name__ == "__main__":
    app.run(debug=True)
```

🤔 **Як думаєш:** Марта Петрівна переходить з «Цукру» на «Рис». В обох товарів лише одна одиниця, `KG`, тож `update_units` поверне те саме `unit.value = "KG"`. Скільки callbacks виконає сервер?

1. Один — `update_units`; одиниця не змінилась, тож графік не чіпаємо.
2. Два — `update_units`, а за ним `update_trend`.

Як ланцюжок спрацьовує, коли Марта Петрівна обирає «Молоко» (одиниця до цього була `KG`):

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph P1 ["користувач змінив commodity.value"]
        direction LR
        A1["commodity.value<br>= Milk"]
        A2["unit.value<br>= KG (старе)"]
    end
    subgraph P2 ["update_units(Milk, KG)"]
        direction LR
        B1["units_for(Milk)<br>= [KG, L]"]
        B2{"KG у списку?"}
        B3["так: лишаємо KG<br>options = [KG, L]"]
        B1 --> B2 --> B3
    end
    subgraph P3 ["update_trend(KG, 0, Milk, [2014, 2026])"]
        direction LR
        C1["select_prices<br>Milk, KG"]
        C2["«Молоко: медіана 46.99 грн/кг»<br>у 2.0 раза більше, ніж у 12.2018"]
        C1 --> C2
    end
    P1 --> P2 --> P3

    class A1 warning
    class A2 step
    class B1 step
    class B2 decision
    class B3 success
    class C1 step
    class C2 success
```

Зверни увагу: `unit.value` не змінився (було `KG`, лишилось `KG`), але `update_trend` все одно спрацював. Dash запускає наступну ланку, бо `update_units` **записав** `unit.value`, — порівнювати старе й нове значення він не стає. Перевірено в браузері: при переході «Цукор» → «Рис» (обидва лише `KG`) обидва callbacks виконались і заголовок змінився на «Рис: медіана 52.26 грн/кг».

??? success "Перевір себе"

    Варіант 2. У браузері (Playwright) на кожну зміну товару — рівно два запити до сервера: спершу `unit.options` + `unit.value`, потім `trend.figure` зі зміненим входом `unit.value`. Так і для «Цукор» → «Рис», і для «Рис» → «Молоко». Навіть при відкритті сторінки запитів два, а не три: Dash бачить, що `update_trend` залежить від виходу `update_units`, і чекає на нього, замість того щоб викликати графік двічі.

![Крок 7: обрано «Молоко», розкрите меню одиниць із варіантами KG і L; графік молока в KG з 2018 року](img/dash_step_07_chain.png)

`State("unit", "value")` в `update_units` потрібен, щоб не скидати одиницю без потреби: обрав молоко в `L`, перейшов на сметану — лишаєшся в `L`, бо вона там теж є.

### Коли входів кілька, хто саме змінився?

У кроці 7 тимчасово додай `from dash import ctx` і всередині `update_trend` надрукуй `print(ctx.triggered_id, ctx.triggered_prop_ids)`. Натисни кнопку, потім зміни одиницю молока з кілограмів на літри. Побачиш `show` і `unit`. На початковому виклику без події `triggered_id` дорівнює `None`. Коли одночасно змінилися кілька властивостей, переглянь усі ключі `triggered_prop_ids`. Контекст доступний під час виклику Dash, тому прибери цей діагностичний рядок перед прямим викликом функції в тесті.

— Я не натискав «Показати», а роки застосувалися!

— Що ти змінив перед цим?

— Одиницю. Ага. Вона запустила функцію, а та заодно прочитала роки.

Це важливо й для фінального застосунку. Поки рухаєш лише повзунок, `years.value` чекає. Будь-який вхід `save_selection` може застосувати поточні роки. Якщо за умовою підтвердження має бути обов’язковим, лиши єдиним `Input` кнопку, а всі поля форми передай як `State`.

---

**Перевір самостійно.** Перемкни товар із хліба на олію. Перевір, чи узгоджені доступні одиниці, вибране значення й підпис графіка після зміни.

← [6. Dash State і Input. Оновлення за кнопкою](dash_06_state.md) · [8. Картки KPI та CSS у Dash](dash_08_kpi.md) →
