# Dash State і Input. Оновлення за кнопкою

Урок 6/12 · [Підготовка](dash.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

У папці проєкту виконай `python step_06_state.py`.

## Крок 6. Кілька входів, State і кнопка { #step-6 }

— У callback два значення. Нехай обидва запускають графік.

Анна пересунула край повзунка. Графік змінився, хоча кнопки вона не торкнулась.

— Я обіцяла Марті, що вона зможе спокійно вибрати роки. Але якщо прибрати роки з функції, як вона їх дізнається?

Анна показала на чернетку листа.

— Коли я змінюю адресу, лист уже летить?

— Аж коли натиснеш «Надіслати». Отже, кнопку треба слухати, а роки прочитати в мить натискання.

— У Dash подію запускає зміна **Input**, а поточне значення можна прочитати через **State**.

Соломія накреслила поруч інший приклад. Для пошуку за містом текст чекатиме, доки хтось натисне «Знайти».

Марта Петрівна хоче подивитись лише «воєнні» роки. Додаємо `dcc.RangeSlider` з роками. Анна питає себе: «Якщо слайдер стане `Input`, скільки разів перерахується графік, поки Марта Петрівна тягне повзунок з 2014 до 2022?» Відповідь — на кожен проміжний рік, вісім перерахунків замість одного. Тому:

- **`Input("show", "n_clicks")`** — тригер: callback спрацьовує лише від натискання кнопки (`n_clicks` — лічильник натискань);
- **`State("commodity", "value")`, `State("years", "value")`** — значення читаються в момент виклику, але їхня зміна **не** запускає callback;
- **`prevent_initial_call=True`** — не викликати callback на старті (кнопку ще ніхто не натискав), тому початковий графік кладемо в layout одразу;
- **`raise PreventUpdate`** — «нічого не змінюй»: якщо меню очистили хрестиком, графік лишається попереднім, а не падає з помилкою.

```python title="step_06_state.py"
"""Крок 6. Кілька входів, State і кнопка: рахуємо лише тоді, коли користувач натиснув «Показати»."""
from dash import Dash, Input, Output, State, dcc, html
from dash.exceptions import PreventUpdate

import data
import figures

data.load_prices()
FIRST_YEAR, LAST_YEAR = data.year_bounds()

app = Dash(__name__)

app.layout = html.Div([
    html.H1("Хлібний кошик: ціни на хліб"),
    html.Label("Товар", htmlFor="commodity"),
    dcc.Dropdown(id="commodity", options=data.commodity_options(), value=data.DEFAULT_COMMODITY),
    html.Label("Роки", htmlFor="years"),
    dcc.RangeSlider(id="years", min=FIRST_YEAR, max=LAST_YEAR, step=1,
                    value=[FIRST_YEAR, LAST_YEAR],
                    marks={y: str(y) for y in range(FIRST_YEAR, LAST_YEAR + 1, 2)}),
    html.Button("Показати", id="show", n_clicks=0),
    html.P(id="message"),
    # prevent_initial_call нижче означає: на старті callback не викликається,
    # тож початковий графік кладемо в layout одразу
    dcc.Graph(id="trend", figure=figures.trend_figure(
        data.select_prices(data.DEFAULT_COMMODITY, data.DEFAULT_UNIT),
        data.DEFAULT_COMMODITY, data.DEFAULT_UNIT)),
])


@app.callback(
    Output("trend", "figure"),
    Output("message", "children"),
    Input("show", "n_clicks"),          # тригер: лише кнопка
    State("commodity", "value"),        # State: читаємо значення, але не реагуємо на зміну
    State("years", "value"),
    prevent_initial_call=True,
)
def update_trend(n_clicks, commodity, years):
    if not commodity:                   # меню очистили хрестиком → нічого не міняємо
        raise PreventUpdate
    unit = data.units_for(commodity)[0]
    prices = data.select_prices(commodity, unit, years)
    message = f"Натискань: {n_clicks}. Показано {years[0]}–{years[1]}, рядків: {len(prices)}."
    return figures.trend_figure(prices, commodity, unit), message


if __name__ == "__main__":
    app.run(debug=True)
```

🤔 **Як думаєш:** Марта Петрівна зсунула лівий повзунок на 2022 і обрала в меню «Цукор», але кнопку «Показати» ще не натиснула. Що на графіку?

1. Цукор за 2022–2026.
2. Цукор за всі роки — меню ж змінилось.
3. Досі хліб за всі роки.

Зсуваємо лівий повзунок на 2022 і тиснемо «Показати»:

![Крок 6: роки 2022–2026, під кнопкою «Натискань: 1. Показано 2022–2026, рядків: 1224.», заголовок «… у 2.1 раза більше, ніж у 01.2022»](img/dash_step_06_state.png)

??? success "Перевір себе"

    Варіант 3. Ми повторили це в браузері (Playwright): відкриття сторінки, вісім кроків слайдера і вибір цукру — **нуль** запитів до сервера, заголовок графіка досі «Хліб (борошно 1 ґатунку)…». Обидва фільтри — `State`, а `prevent_initial_call=True` прибрав і виклик на старті. Після кліку «Показати» — один запит, і на графіку цукор за 2022–2026 (у повідомленні — 1265 рядків).

Друга відповідь: **з січня 2022 хліб подорожчав у 2,1 раза** — більш ніж половина всього зростання з 2018 року припала на воєнні роки.

Callback має два `Output` — і повертає кортеж із двох значень у тому самому порядку. `Input` і `State` можна змішувати як завгодно, але аргументи функції йдуть у порядку декоратора: спершу всі `Input`, потім усі `State`. Теорія — у довіднику, [«Input / Output / State»](../reference/dash_architecture.md#input--output--state-управління-потоком-даних) і [«Патерн раннього виходу»](../reference/dash_architecture.md#патерн-раннього-виходу-preventupdate).

!!! tip "`PreventUpdate` чи `no_update`"
    `raise PreventUpdate` скасовує **весь** callback: жоден `Output` не зміниться. Якщо треба оновити лише частину виходів — поверни `dash.no_update` на місці тих, які лишаються як були.

### Чому роки змінилися, а графік залишився { #callback-state }

— Тарасе, ти зараз редагуєш фільтри чи вже показуєш результат Марті?

— Редагую. Ще тільки перший рік виставив.

У кроці 6 є два набори значень. Меню та повзунок містять чернетку. Графік і повідомлення описують останній застосований вибір. Розіграйте сцену вдвох. Один змінює сторінку, другий називає аргументи до виклику.

| Дія | Виклик `update_trend` у кроці 6 | Що видно |
|---|---|---|
| Відкрити | немає, `prevent_initial_call=True` | початкова фігура з `layout` |
| Вибрати цукор і 2024–2026 | немає, змінились тільки `State` | попередній графік |
| Натиснути вперше | `update_trend(1, "Sugar", [2024, 2026])` | нова фігура і текст |
| Очистити меню й натиснути | `update_trend(2, None, [2024, 2026])` | `PreventUpdate` зберігає обидва попередні виходи |

`Input` передає значення і може запустити функцію. `State` передає поточне значення під час виклику. Сам по собі він нічого не зберігає між сторінками. Порядок аргументів тут такий самий, як у декораторі після виходів. `return figure, message` заповнює два виходи в порядку оголошення.

**Зміни поведінку.** У копії кроку 6 додай `from dash import no_update`. Заміни `raise PreventUpdate` на `return no_update, "Select a product"`. Тепер графік залишиться, а текст зміниться. `None` теж є значенням, тому ним не слід позначати «залиш як було». Перевір різницю в [Advanced Callbacks](https://dash.plotly.com/advanced-callbacks).

---

**Перевір самостійно.** Зміни діапазон років двічі й натисни кнопку один раз. Передбач, коли запуститься callback та які роки він отримає.

← [5. Перший callback у Dash. Input та Output](dash_05_callback.md) · [7. Ланцюжок callbacks і залежні фільтри Dash](dash_07_chain.md) →
