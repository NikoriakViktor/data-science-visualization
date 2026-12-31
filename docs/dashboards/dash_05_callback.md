# Перший callback у Dash. Input та Output

Урок 5/12 · [Підготовка](dash.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

У папці проєкту виконай `python step_05_callback.py`.

## Крок 5. Перший callback { #step-5 }

Якщо запис `@app.callback(...)` ще не очевидний, повтори [декоратори як архітектурний інструмент](https://nikoriak.dev/python-fundamentals/03_functions/06_decorators_architecture/). Тут декоратор реєструє залежності між компонентами, а Python-функція обчислює результат.

Марта Петрівна питає: «Я обрала цукор, а графік досі про хліб. Він сам не зміниться?» Анна ставить питання точніше: «Як сказати Dash: коли змінилося *це* меню, перерахуй *той* графік?»

**Callback** — функція, яку Dash викликає, коли змінюється властивість компонента. Декоратор описує зв'язок: `Input("commodity", "value")` — слухати властивість `value` меню `commodity`, `Output("trend", "figure")` — результат функції покласти у властивість `figure` графіка `trend`. Значення `Input` приходять у функцію **як аргументи в тому самому порядку**, що й у декораторі.

```python title="step_05_callback.py"
"""Крок 5. Перший callback: обрав товар у меню → графік перемалювався."""
from dash import Dash, Input, Output, dcc, html

import data
import figures

data.load_prices()  # прогріваємо кеш до першого запиту

app = Dash(__name__)

app.layout = html.Div([
    html.H1("Хлібний кошик: ціни на хліб"),
    html.Label("Товар", htmlFor="commodity"),
    dcc.Dropdown(id="commodity", options=data.commodity_options(),
                 value=data.DEFAULT_COMMODITY, clearable=False),
    dcc.Graph(id="trend"),
])


@app.callback(
    Output("trend", "figure"),      # куди покласти результат: властивість figure компонента trend
    Input("commodity", "value"),    # що слухати: властивість value меню commodity
)
def update_trend(commodity):
    unit = data.units_for(commodity)[0]   # поки беремо першу одиницю; одиниці — у кроці 7
    prices = data.select_prices(commodity, unit)
    return figures.trend_figure(prices, commodity, unit)


if __name__ == "__main__":
    app.run(debug=True)
```

🤔 **Як думаєш:** у layout `dcc.Graph(id="trend")` створено без `figure`. Що Марта Петрівна побачить одразу після відкриття сторінки, ще нічого не обравши?

1. Порожні осі, як у кроці 2, — callback чекає на зміну меню.
2. Графік хліба.

Під час старту Dash викликає кожен callback один раз із початковими значеннями — тому графік з'являється одразу, без кліку.

??? success "Перевір себе"

    Варіант 2. Ми відкрили сторінку в браузері (Playwright, headless Chromium) і рахували запити до `/_dash-update-component`: одразу після завантаження — рівно один, для `trend.figure`, без жодного зміненого входу. Це і є початковий виклик `update_trend("Bread (first grade flour)")`. Після вибору цукру — ще один запит, тепер зі зміненим `commodity.value`.

Оберемо «Цукор»:

![Крок 5: у меню обрано «Цукор», заголовок «Цукор: медіана 30.52 грн/кг — у 3.5 раза більше, ніж у 03.2014»; на сірому тлі видно один ринок із піком понад 60 грн у 2022 році](img/dash_step_05_callback.png)

Що відбувається між кліком і новим графіком:

```mermaid
sequenceDiagram
    participant U as Марта Петрівна
    participant B as браузер (React)
    participant S as сервер Dash (Flask)
    participant F as update_trend
    participant D as data.py, figures.py
    U->>B: обирає «Цукор» у меню
    B->>S: POST /_dash-update-component<br>commodity.value = "Sugar"
    S->>F: update_trend("Sugar")
    F->>D: units_for, select_prices,<br>trend_figure
    D-->>F: Figure (дані з кешу, ~3 мс фільтр)
    F-->>S: return fig
    S-->>B: JSON фігури
    B-->>U: Plotly.js перемальовує графік
```

Браузер не перезавантажує сторінку: він надсилає на сервер лише **змінене значення**, а назад отримує лише **нову властивість** `figure`. Python працює тільки на сервері; у браузері — React і Plotly.js. Повний цикл запиту — у довіднику, [«Повний цикл мережевої взаємодії»](../reference/dash_architecture.md#повний-цикл-мережевої-взаємодії).

!!! warning "Типова помилка: id з одруківкою"
    Callback слухає компонент, якого немає в layout, — наприклад, `Input("comodity", "value")` замість `"commodity"`. Python не падає: сервер стартує, а в браузері на панелі помилок (`debug=True`) з'являється:

    ```text
    ID not found in layout
    Attempting to connect a callback Input item to component:
      "comodity"
    but no components with that id exist in the layout.
    ```

    Без `debug=True` графік просто мовчки не оновлюється — тому під час розробки завжди запускай з `debug=True`.

### Шлях одного вибору від мишки до графіка { #callback-trace }

— Я вже знаю, як перевірити, — сказала Соломія. — Поставлю `print` перед макетом і ще один усередині `render`.

Вона запустила `projects/dispatch/dash_app.py` з [вправи про рейс](index.md#dispatch), дочекалася першого звіту й вибрала «Школа». У терміналі з’явився тільки другий напис.

— Дивно. У Streamlit я бачила початок файлу щоразу. А тут сторінка змінилася, хоча макет я вдруге не будувала. Хто передав моїй функції «Школа»?

Анна прикрила долонею тіло функції. Залишила тільки декоратор.

— Знайди, де вказано, звідки взяти вибір і куди повернути відповідь.

— `Input("place", "value")` бере значення меню. А `Output("result", "children")` віддає результат у секцію. То я можу оновити заголовок, числа й список дзвінків разом. Інші меню рухати не треба.

— Така функція зворотного виклику називається **callback**.

Соломія вибрала 10:03, тоді змінила дату на 4 листопада. Перевірила, що в секції зникли і чотири набори, і нагадування про R4. Простеж у `render`, що отримує `metrics` за відсутності журналу. Потім знайди відповідну пару входу й виходу для графіка цін.

— Знайди в коді, де ми викликаємо `update_trend("Sugar")`.

— Тут є `def`, а виклику немає. Я б уже дописала його внизу.

У [Basic Callbacks](https://dash.plotly.com/basic-callbacks) подивись, як записано пару «компонент, властивість». Простежимо крок 5 у двох різних місцях — у Python на сервері й у вкладці браузера.

1. **Реєстрація.** Python читає модуль. Декоратор над `def` реєструє функцію для виходу `trend.figure`. Dash запам’ятовує, що для неї потрібен `commodity.value`. На цьому етапі Марта ще нічого не вибирала.
2. **Перше відкриття.** Браузер отримує дерево і граф залежностей. Меню вже має значення. За замовчуванням Dash викликає callback із цим значенням, тому хліб з’являється без кліку.
3. **Подія.** Марта вибирає «Цукор». Браузер змінює `commodity.value` на `"Sugar"`. Залежність визначає, який серверний callback треба викликати. На сервер надходить значення, а весь CSV залишається там.
4. **Аргумент.** У нашому позиційному записі перший `Input` стає першим аргументом. Змінну `commodity` можна назвати `product`, якщо змінити її і в тілі функції. Рядок `"commodity"` у декораторі має й далі відповідати `id` меню.
5. **Обчислення.** `units_for("Sugar")[0]` дає `"KG"`. `select_prices` відбирає рядки, `trend_figure` будує фігуру. Якби функція повертала один лише рядок заголовка, це був би неправильний тип для `figure`.
6. **Відповідь.** Dash серіалізує результат. Браузер підставляє його у `trend.figure`, а Plotly перемальовує графік. Меню лишається на місці. `Output` вказує адресу результату, його не передають аргументом у `update_trend`.

**Дослід.** Встав `print("trend", repr(commodity), flush=True)` на початку функції. У браузері відкрий інструменти розробника, вкладку Network, очисть список і вибери цукор. Знайди запит `_dash-update-component`. У Payload порівняй `inputs` та `output` із декоратором. У Response знайди `trend` і `figure`. Після цього згорни меню, не змінюючи значення. Чи з’явився новий виклик саме цієї функції?

---

**Перевір самостійно.** Простеж один вибір товару від Dropdown до графіка. Назви вхідну властивість, аргумент функції та вихідну властивість.

← [4. Графік Plotly у Dash через dcc.Graph](dash_04_graph.md) · [6. Dash State і Input. Оновлення за кнопкою](dash_06_state.md) →
