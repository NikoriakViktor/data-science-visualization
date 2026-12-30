# Приклад Dash: дашборд із кліком по графіку за 10 кроків

**Коротко.** Щоб графік у Dash працював як кнопка, підпиши callback на `clickData` компонента `dcc.Graph`: він отримає точку, на яку натиснули, і покаже її деталі. Тут 10 кроків, кожен додає одну річ: від першого числа на сторінці до кліку, свого CSV, тестів і контейнера.

!!! note "📖 Історія · графік, на який можна натиснути"
    Ірина, власниця кафе «Смачно», щоранку відкриває дашборд, який Анна зібрала на Streamlit. Сьогодні вона торкнулась стовпчика «П'ятниця» на графіку. Нічого не сталося. Торкнулась іще раз. «Анно, а чому він не натискається? Я ж хочу побачити, що було *саме в п'ятницю*».

    Анна звикла, що графік лише показує відповідь. Ірина сприймає його як кнопку. І має рацію: на що ще натискати, як не на те, що здивувало?

> **Головне питання розділу** (його ставить Ірина): «Чи можу я натиснути на те, що мене здивувало, і відразу побачити, що всередині?»

**Чому Dash.** У [Streamlit-версії](streamlit_zero_to_hero.md) кожна дія запускає весь скрипт згори донизу. У Dash дія викликає лише ті функції, які на неї підписані, а графік уміє повідомляти, на що натиснули. Клік по графіку вміє й Streamlit, але тут цікаво інше: побачити, як той самий екран збирається за іншою моделлю.

**Що вже готове.** Файл `pipeline.py` узято зі Streamlit-версії без жодної зміни: `load_orders()`, `enrich_all()`, `calc_kpis()`, `group_by_day()`. Дані ті самі: 244 чеки одного ресторану з відкритого набору `tips`. Анна міняє лише екран.

![Готовий дашборд: клік по п'ятниці показує 19 її чеків](img/dash_steps/dash_bistro_final.png)

## Сходи складності { #growth }

Кожен крок додає одну річ. І кожен починається з того, чого не зміг попередній.

| Крок | Що вже вміє сторінка | Чого бракує |
|---|---|---|
| [1](#step-1) | відкривається й бачить дані | одне число, а не відповідь |
| [2](#step-2) | показує KPI і графік | нічого не можна обрати |
| [3](#step-3) | реагує на вибір днів | перемалювання зачіпає все одразу |
| [4](#step-4) | кожна дія оновлює лише своє | графік не натискається |
| [5](#step-5) | клік по дню відкриває його чеки | назад до всіх днів не повернутися |
| [6](#step-6) | вибір можна скасувати | чеки чужі, а не Ірини |
| [7](#step-7) | приймає свій CSV | усе розкидано по семи файлах |
| [8](#step-8) | один застосунок, один звіт | перевірено лише руками |
| [9](#step-9) | тести за секунду | працює тільки на ноутбуці Анни |
| [10](#step-10) | живе в контейнері | далі вирішуєш ти |

## Підготовка { #setup }

Код кожного кроку лежить у теці [`projects/dash_bistro/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bistro).

```bash
git clone https://github.com/NikoriakViktor/data-science-visualization.git
cd data-science-visualization/projects/dash_bistro
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

---

## Крок 1. Перша сторінка { #step-1 }

Анна починає так само, як зі Streamlit: що найменше має з'явитися в браузері, щоб знати, що все працює разом?

```python
# step_01_run.py
from dash import Dash, html

from pipeline import load_orders

orders = load_orders()

app = Dash(__name__)
app.layout = html.Div([
    html.H1("Bistro Analytics"),
    html.P(f"Чеків у базі: {len(orders)}"),
])

if __name__ == "__main__":
    app.run(debug=True)
```

```bash
python step_01_run.py
```

**Результат:** на `http://127.0.0.1:8050` заголовок і рядок «Чеків у базі: 244».

![Крок 1: заголовок і кількість чеків](img/dash_steps/step_01_run.png)

**Як це працює.** Dash-застосунок запускають звичайним `python`, бо сервер створює сам файл: `app.run()`. А сторінка — це **значення**: дерево об'єктів, записане в `app.layout`. `html.H1` відповідає тегу `<h1>`, `html.Div` — контейнеру.

`debug=True` перезавантажує сторінку після збереження файлу й показує помилки просто в браузері. На справжньому сервері його вимикають ([крок 10](#step-10)).

**Точка росту.** Сторінка відкрилась, але Ірині число 244 ні про що не каже. Вона питає, скільки заробили.

---

## Крок 2. Layout: числа й графік { #step-2 }

Числа вже вміє рахувати `calc_kpis()`, суми за днями — `group_by_day()`. Бракує тільки вигляду. Анна виносить його у два маленькі файли: `components.py` (картки) і `figures.py` (графіки).

```python
# step_02_layout.py
rich = enrich_all(load_orders())

app = Dash(__name__)
app.layout = html.Div([
    html.H1("Bistro Analytics"),
    html.Div(kpi_cards(calc_kpis(rich)), className="kpis"),
    dcc.Graph(figure=day_figure(group_by_day(rich))),
])
```

![Крок 2: чотири картки й стовпчики за днями](img/dash_steps/step_02_layout.png)

**Як це працює.** `dcc.Graph` показує будь-яку фігуру Plotly. `day_figure()` повертає таку фігуру зі списку словників і нічого не рахує сама. Найбільший стовпчик вона фарбує, решту лишає сірими, щоб око одразу знайшло суботу.

```python
# figures.py, усередині day_figure()
rows = sorted(by_day, key=lambda r: r[metric], reverse=True)
accent = selected or (rows[0]["day"] if rows else None)
fig = go.Figure(go.Bar(
    x=[r["day_ua"] for r in rows],
    y=[r[metric] for r in rows],
    customdata=[r["day"] for r in rows],          # код дня: він повернеться з кліком
    marker_color=[ACCENT if r["day"] == accent else GREY for r in rows],
))
```

На `customdata` поки що не зважай: це місце, де Анна залишила собі підказку на [крок 5](#step-5).

Файл `assets/style.css` підключати не треба: Dash сам бере все з теки `assets/`.

**Точка росту.** Екран гарний і нерухомий. «А без четверга?» — питає Ірина. Щоб відповісти, Анні довелося б правити код.

---

## Крок 3. Перший callback { #step-3 }

У Streamlit Анна поставила б віджет і написала під ним звичайний код. Тут сторінка вже побудована. Хто її змінить?

🤔 **Як думаєш:** Ірина прибрала четвер зі списку. Скільки разів виконається рядок `print("▶ файл виконано")` на початку файлу?

```python
# step_03_callback.py
print("▶ файл виконано")
rich = enrich_all(load_orders())

app = Dash(__name__)
app.layout = html.Div([
    html.H1("Bistro Analytics"),
    dcc.Dropdown(id="days", options=DAY_OPTIONS, value=list(DAY_UA), multi=True),
    html.Div(id="kpis", className="kpis"),
    dcc.Graph(id="by-day"),
])


@app.callback(
    Output("kpis", "children"),
    Output("by-day", "figure"),
    Input("days", "value"),
)
def update(days):
    print("  update:", days)
    chosen = [o for o in rich if o.day in (days or [])]
    return kpi_cards(calc_kpis(chosen)), day_figure(group_by_day(chosen))
```

**Результат.** Відкрили сторінку й прибрали четвер. У терміналі:

```text
▶ файл виконано
  update: ['Thur', 'Fri', 'Sat', 'Sun']
  update: ['Fri', 'Sat', 'Sun']
```

![Крок 3: без четверга](img/dash_steps/step_03_callback.png)

**Як це працює.** Файл виконався один раз, а після вибору спрацювала тільки функція `update`. Декоратор читається як речення: «коли зміниться `value` компонента `days`, виклич функцію й поклади результати в `children` компонента `kpis` та `figure` компонента `by-day`».

Перший виклик стався сам, ще до будь-якої дії: так Dash заповнює порожні місця під час відкриття сторінки.

!!! tip "Порівняй зі Streamlit"
    На [такому самому кроці](streamlit_zero_to_hero.md#step-2) у Streamlit рядок «скрипт стартував» друкувався після кожного кліку, а `load_orders()` щоразу читала дані. Тут читання сталося один раз, і кеш поки не потрібен.

Чому `days or []`? Якщо прибрати всі дні, поле може віддати порожнє значення. Без цієї дрібниці `o.day in None` впаде з `TypeError`.

**Точка росту.** Анна хоче додати перемикач «виручка / кількість / середній чек» для графіка. Якщо дописати його сюди, то перемикач графіка перерахує й картки, яких він не стосується.

---

## Крок 4. Дві функції замість однієї { #step-4 }

Анна питає себе не «який код написати», а «що від чого залежить?» Картки залежать від днів. Графік — від днів і від показника.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    D["days"]:::decision --> K["update_kpis"]:::step --> KP["картки"]:::success
    D --> B["update_by_day"]:::step --> G["графік"]:::success
    M["metric"]:::decision --> B
```

```python
# step_04_graph.py
@app.callback(Output("kpis", "children"), Input("days", "value"))
def update_kpis(days):
    print("  update_kpis")
    return kpi_cards(calc_kpis(choose(days)))


@app.callback(Output("by-day", "figure"), Input("days", "value"), Input("metric", "value"))
def update_by_day(days, metric):
    print("  update_by_day:", metric)
    return day_figure(group_by_day(choose(days)), metric)
```

**Результат.** Відкрили сторінку й перемкнули показник на середній чек:

```text
  update_kpis
  update_by_day: revenue
  update_by_day: avg_bill
```

![Крок 4: середній чек за днями](img/dash_steps/step_04_graph.png)

Третій рядок один: картки ніхто не чіпав. І несподівана відповідь на екрані: за виручкою перша субота, а за середнім чеком — неділя.

**Правило.** Один callback — один результат на екрані. Намалюй стрілки «від чого залежить», і код повторить малюнок. Глибше про граф залежностей — [архітектура Dash](dash_architecture.md).

**Точка росту.** У п'ятницю виручка у п'ять разів менша, ніж у суботу. Ірина натискає на цей стовпчик. Тиша, як і в перший день.

---

## Крок 5. Графік як кнопка { #step-5 }

Досі `Input` слухав списки й перемикачі. А що, як слухати сам графік? У `dcc.Graph` є властивість `clickData`: після кліку браузер кладе туди опис точки, на яку натиснули.

🤔 **Як думаєш:** що лежить у `clickData`, коли сторінка щойно відкрилась і ніхто ще нічого не натискав?

```python
# step_05_click.py
def clicked_day(click):
    """clickData → код дня. До першого кліку Dash передає None."""
    return click["points"][0]["customdata"] if click else None


@app.callback(
    Output("by-day", "figure"),
    Output("bills", "figure"),
    Input("by-day", "clickData"),
)
def show_day(click):
    day = clicked_day(click)
    bills = [o.total_bill for o in rich if day in (None, o.day)]
    title = f"{DAY_UA[day] if day else 'Усі дні'}, чеків: {len(bills)}"
    return day_figure(group_by_day(rich), selected=day), bills_figure(bills, title)
```

![Крок 5: клік по п'ятниці показує її 19 чеків](img/dash_steps/step_05_click.png)

**Як це працює.** Ось де знадобилась `customdata` з кроку 2. На осі написано «П'ятниця», а в даних день зветься `Fri`. Анна поклала код дня в кожен стовпчик, і він повернувся разом із кліком. Без цього довелося б перекладати назву назад.

Графік тут водночас і `Input`, і `Output`: клік змінює його власні кольори. Кола немає, бо це різні властивості: слухаємо `clickData`, міняємо `figure`.

**Що побачила Ірина.** П'ятниця слабка не через дешеві чеки. Їх просто 19 проти 87 у суботу. Питання змінилося з «чому мало платять?» на «чому мало приходять?» Заради цього й потрібен був клік.

**Точка росту.** «А як повернутися до всіх днів?» Ірина натискає повз стовпчик, натискає ще раз на той самий. П'ятниця не відпускає: `clickData` пам'ятає останній клік, а «кліку в нікуди» немає.

---

## Крок 6. Кнопка «Усі дні» { #step-6 }

Анна додає кнопку і другу функцію, яка теж пише обраний день:

```python
@app.callback(Output("day", "data"), Input("by-day", "clickData"))
def select_day(click):
    return click["points"][0]["customdata"] if click else None

@app.callback(Output("day", "data"), Input("reset", "n_clicks"))
def reset_day(_):
    return None
```

Сторінка відкривається з червоною позначкою, а в ній:

```text
Duplicate callback outputs
```

Dash не дозволяє двом функціям писати в одне місце: якби спрацювали обидві, чиє значення лишити? Отже, функція має бути одна, і вона повинна знати, **хто її викликав**.

```python
# step_06_reset.py
app.layout = html.Div([
    dcc.Store(id="day"),                              # обраний день; None — усі
    html.H1("Bistro Analytics"),
    html.Button("Усі дні", id="reset"),
    dcc.Graph(id="by-day"),
    dcc.Graph(id="bills"),
])


@app.callback(
    Output("day", "data"),
    Input("by-day", "clickData"),
    Input("reset", "n_clicks"),
    prevent_initial_call=True,
)
def choose_day(click, _):
    if ctx.triggered_id == "reset":
        return None
    return click["points"][0]["customdata"]


@app.callback(Output("by-day", "figure"), Output("bills", "figure"), Input("day", "data"))
def show_day(day):
    bills = [o.total_bill for o in rich if day in (None, o.day)]
    title = f"{DAY_UA[day] if day else 'Усі дні'}, чеків: {len(bills)}"
    return day_figure(group_by_day(rich), selected=day), bills_figure(bills, title)
```

**Як це працює.** З'явилися три нові речі, і кожна відповідає на своє питання:

- `dcc.Store` — **де живе вибір?** Невидимий компонент у браузері. Тепер вибір відокремлено від кліку, і скасувати його легко: записати `None`.
- `ctx.triggered_id` — **хто викликав?** Тут це `"by-day"` або `"reset"`.
- `prevent_initial_call=True` — **чи викликати під час відкриття?** Ні: ще ніхто нічого не обирав.

**Перевірка в браузері:** клік по п'ятниці → «П'ятниця, чеків: 19», кнопка → «Усі дні, чеків: 244», знову той самий стовпчик → «П'ятниця, чеків: 19».

**Правило.** Якщо кілька дій змінюють одне значення, дай значенню власне місце (`Store`) і одну функцію, яка в нього пише. Усі інші лише читають.

**Точка росту.** Ірина переконалась, що все натискається. «Тепер постав туди *мої* чеки».

---

## Крок 7. Свій файл { #step-7 }

Перша думка Анни: зберегти завантажені чеки у змінну модуля, `ORDERS = parse_upload(contents)`. На її ноутбуці все працює.

🤔 **Як думаєш:** що побачить Марта Петрівна, якщо відкриє той самий сайт за хвилину після Ірини?

??? success "Перевір себе"

    Чеки Ірини. Змінна модуля одна на весь сервер, а відвідувачів багато. Гірше того: якщо процесів два, як на [кроці 10](#step-10), то новий файл побачить лише один із них, і дашборд показуватиме то старі, то нові числа.

Чужі чеки не мають потрапляти до сусіда. Тому вони лежать там само, де й вибір дня: у `Store`, тобто в браузері кожного відвідувача.

```python
# step_07_upload.py
@app.callback(
    Output("orders", "data"),
    Output("message", "children"),
    Input("upload", "contents"),
    State("upload", "filename"),
    prevent_initial_call=True,
)
def accept_file(contents, filename):
    try:
        orders = parse_upload(contents)
    except ValueError as error:                       # UnicodeDecodeError теж ValueError
        return no_update, f"{filename} не прийнято: {error}"
    return orders, f"{filename}, чеків: {len(orders)}"


@app.callback(Output("kpis", "children"), Input("orders", "data"))
def update_kpis(rows):
    orders = [Order(*row) for row in rows] if rows else demo   # зі сховища повертаються списки
    return kpi_cards(calc_kpis(enrich_all(orders)))
```

**Як це працює.**

- `State` — значення, яке функції потрібне, але **не** викликає її. Файл завантажили — функція спрацювала й заодно дізналась його назву.
- `no_update` залишає старе значення на місці. Поганий файл не стирає добрі чеки, а лише пояснює, що з ним не так.
- `Store` зберігає JSON, тому кортежі `Order` повертаються звичайними списками. `Order(*row)` збирає їх назад.

Читання файлу Анна винесла в `uploads.py`, щоб перевіряти його без браузера. Спершу вона завантажила добрий файл із двома чеками, а потім зіпсований:

```text
week.csv, чеків: 2
bad.csv не прийнято: рядок 3: не вдалося прочитати числа
```

![Крок 7: зіпсований файл не стер попередні чеки](img/dash_steps/step_07_upload.png)

Після помилки на екрані лишилися $66 з першого файлу. А в сусідній вкладці, яку відкрив інший відвідувач, і далі $4,828 демонстраційних даних.

!!! warning "Межа цього рішення"
    Дані зі `Store` їдуть на сервер із кожним викликом. Для сотень чеків це непомітно, для сотень тисяч буде повільно. Тоді файл лишають на сервері, у базі чи сховищі, а в `Store` кладуть тільки його номер.

**Точка росту.** Клік живе в кроці 6, файл — у кроці 7, показник — у кроці 4. Ірині потрібен один екран, а не сім.

---

## Крок 8. Усе разом { #step-8 }

В `app.py` немає жодної нової ідеї, крім звіту. Анна виписує, хто від чого залежить, і лише потім код:

| Функція | Слухає | Змінює |
|---|---|---|
| `accept_file` | файл | чеки, повідомлення |
| `choose_day` | клік, кнопку, дні, чеки | обраний день |
| `update_kpis` | чеки, дні | картки |
| `update_by_day` | чеки, дні, показник, обраний день | графік днів |
| `update_bills` | чеки, дні, обраний день | графік чеків |
| `download_report` | кнопку звіту | файл CSV |

Одна пастка тут таки є. Ірина натиснула на п'ятницю, а потім прибрала п'ятницю зі списку днів. Вибір лишився б на дні, якого вже немає на екрані, і другий графік був би порожній. Тому новий фільтр і новий файл теж скидають вибір:

```python
# app.py
def choose_day(click, *_):
    """Клік обирає день; кнопка, новий фільтр і новий файл повертають «усі дні»."""
    return click["points"][0]["customdata"] if ctx.triggered_id == "by-day" else None
```

Звіт віддає `dcc.Download`. Кнопка — `Input`, а чеки й дні — `State`: інакше файл завантажувався б після кожної зміни фільтра.

```python
# app.py
@app.callback(
    Output("download", "data"),
    Input("report", "n_clicks"), State("orders", "data"), State("days", "value"),
    prevent_initial_call=True,
)
def download_report(_, rows, days):
    return {"content": report_csv(group_by_day(choose(rows, days))), "filename": "bistro_report.csv"}
```

```bash
python app.py
```

Початок завантаженого `bistro_report.csv`:

```text
день,виручка,чайові,чеків,середній чек
Субота,1778.4,260.4,87,20.44
Неділя,1627.16,247.39,76,21.41
```

У списку днів Dash сам дописує англійське «4 selected». В `app.py` це виправляє параметр `labels`, а тексти лежать у `components.py`.

На телефоні картки й графіки стають один під одним, бо сітка в `style.css` сама рахує, скільки стовпців уміщається.

![Дашборд на екрані телефона](img/dash_steps/mobile.png){ width="320" }

**Точка росту.** Шість функцій слухають одна одну. Після кожної зміни Анна натискає все руками. Одного дня вона щось пропустить.

---

## Крок 9. Тести без браузера { #step-9 }

🤔 **Як думаєш:** чи потрібен браузер, щоб перевірити клік по стовпчику?

Callback — звичайна функція. Декоратор лише записує, коли її викликати. Тож у тесті її викликають напряму:

```python
# tests/test_app.py
def test_saturday_is_the_best_day():
    fig = app.update_by_day(None, DAYS, "revenue", None)
    assert (fig.data[0].x[0], fig.data[0].y[0]) == ("Субота", 1778.4)


def test_click_changes_only_the_day():
    fig = app.update_bills(None, DAYS, "Fri")
    assert fig.layout.title.text == "П'ятниця, чеків: 19"
```

Є одна функція, якій самих аргументів мало: `choose_day` питає `ctx`, хто її викликав. Тест підставляє відповідь:

```python
# tests/test_app.py
@pytest.mark.parametrize("source, expected", [("by-day.clickData", "Sat"), ("reset.n_clicks", None), ("days.value", None)])
def test_who_changed_the_day(source, expected):
    context_value.set(AttributeDict(triggered_inputs=[{"prop_id": source}]))
    assert app.choose_day({"points": [{"customdata": "Sat"}]}, 1, DAYS, None) == expected
```

Решта тестів беруть на себе невдачі: файл без стовпців, слово замість числа, нульову суму, порожній файл, жодного обраного дня.

```bash
pip install pytest
pytest -q
```

```text
...................                                                      [100%]
19 passed in 0.56s
```

**Чого ці тести не бачать.** Чи справді браузер надішле `clickData`, чи не роз'їхалась сторінка. Для цього є `dash_duo`, який відкриває Chrome: приклад — у [дашборді для Марти Петрівни](../dashboards/dash.md).

**Точка росту.** Усе перевірено, а посилання Ірині дати не можна: сайт живе, доки в Анни відкритий ноутбук.

---

## Крок 10. Контейнер і сервер { #step-10 }

`app.run(debug=True)` — сервер для розробки. Він показує код помилки кожному, хто її побачить. Для справжніх відвідувачів потрібен інший, наприклад `gunicorn`. Йому віддають `app.server`, Flask-застосунок усередині Dash:

```python
# app.py
server = app.server                                   # його запускає gunicorn
```

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PORT=8050
EXPOSE 8050
CMD ["sh", "-c", "gunicorn app:server --bind 0.0.0.0:${PORT} --workers 2"]
```

```bash
docker build -t bistro-dash .
docker run --rm -p 8050:8050 bistro-dash
```

Згадай крок 7. Процесів тепер два (`--workers 2`), і запити однієї людини потрапляють то в один, то в другий. Дашборд цього не помічає, бо жоден процес нічого не пам'ятає про відвідувача: усе приходить із браузера.

Цей образ запустить будь-який хостинг із Docker. Порт він передасть через змінну `PORT`.

**Точка росту.** Посилання відкриє кожен, хто його має. Для демонстраційних даних це добре. Якщо сервер зберігатиме справжні чеки, перед ним потрібен вхід за паролем.

## Чим закінчилась історія { #solution }

Ірина натискає на п'ятницю і бачить 19 чеків. Не телефонує. Наступного тижня в п'ятницю в кафе з'являється жива музика.

Те саме завдання — дві моделі:

| Питання | Streamlit | Dash |
|---|---|---|
| Що відбувається після дії? | весь скрипт знову | лише підписані функції |
| Де живе вибір? | `st.session_state` на сервері | `dcc.Store` у браузері |
| Навіщо кеш? | щоб не читати дані щоразу | дані читаються один раз на старті |
| Як скинути вибір? | `on_click` | `Store` і `ctx.triggered_id` |
| Коли обирати? | перший екран за вечір | багато елементів, що залежать один від одного |

А `pipeline.py` в обох однаковий. Саме тому Анна змінила бібліотеку й не переписала жодного розрахунку.

## 🧭 Перевір розуміння { #check }

**1.** Чому `day_figure()` кладе код дня в `customdata`, якщо назва дня вже є на осі?

??? success "Відповідь"

    Назва — для людини, її можна перекласти чи скоротити. Код — для програми, за ним шукають у даних. Клік повертає обидва, а покладатися варто на той, що не зміниться.

**2.** Чим `State` відрізняється від `Input` і що станеться, якщо у звіті замінити перше на друге?

??? success "Відповідь"

    Обидва передають значення у функцію, але викликає її лише `Input`. Зі всіма `Input` звіт завантажувався б після кожної зміни днів.

**3.** Чому дві функції не можуть писати в один `Output` і як це обійти?

??? success "Відповідь"

    Незрозуміло, чиє значення правильне. Зроби одну функцію з кількома `Input` і спитай `ctx.triggered_id`, хто її викликав.

**4.** Глобальна змінна `rich` на кроці 3 нікому не шкодила. Чому на кроці 7 вона стала проблемою?

??? success "Відповідь"

    На кроці 3 її лише читали, і дані були однакові для всіх. На кроці 7 її довелося б змінювати, а дані в кожного свої.

## Що далі: зроби сам

1. **Ще один клік.** Нехай клік по стовпчику в `bills` показує таблицю чеків із такою сумою.
2. **Обід чи вечеря.** Додай `dcc.Checklist` зі змінами. Які з шести функцій мають його слухати? Спершу допиши таблицю з кроку 8.
3. **Скинути файл.** Кнопка «Повернути демонстраційні дані». Хто вже пише в `orders` і що з цього випливає?
4. **Тест.** Перевір, що новий файл скидає обраний день.

Більший дашборд на Dash, з двома сторінками, вкладками й ланцюжком фільтрів, — [Dash і Plotly для Марти Петрівни](../dashboards/dash.md). Як Dash влаштований усередині — [архітектура Dash](dash_architecture.md).

## Документація { #docs }

- [Dash: Basic callbacks](https://dash.plotly.com/basic-callbacks) — `Input`, `Output`, `State`.
- [Dash: Interactive graphing](https://dash.plotly.com/interactive-graphing) — `clickData`, `hoverData`, `selectedData`.
- [Dash: Determining which callback input changed](https://dash.plotly.com/determining-which-callback-input-changed) — `ctx.triggered_id`.
- [Dash: Sharing data between callbacks](https://dash.plotly.com/sharing-data-between-callbacks) — `dcc.Store` і чому не глобальні змінні.
- [Dash: Upload](https://dash.plotly.com/dash-core-components/upload) і [Download](https://dash.plotly.com/dash-core-components/download).
- [Dash: Testing](https://dash.plotly.com/testing) — тести функцій і `dash_duo`.
