# Dash Python: дашборд на Plotly з нуля за 12 кроків

**Коротко.** Дашборд на Dash складається з двох частин: `app.layout` описує, що є на сторінці, а функції з `@app.callback` змінюють її після дій користувача. Графік Plotly вставляють у `dcc.Graph`. Тут 12 кроків від першого застосунку до кількох сторінок, тестів і деплою.

— Я натиснула на Чернівці, — сказала Марта Петрівна.

— І що сталося?

— Нічого. Я тому й телефоную.

Соломія відкрила листування. Під учорашнім знімком зі Streamlit Анна надіслала ескіз карти. Марта Петрівна натискала на ескіз.

— От якби я могла відкрити карту й сама подивитися, скільки там коштує хліб. І щоб молоко, яке я вибрала на попередній сторінці, не перетворювалося знову на хліб.

Анна записала три питання. **Що є на екрані? Що має змінитися? Що має залишитися?** Перше приведе нас до `layout`, друге до `callback`, третє до спільного стану сторінок.

Якщо вже запустив `app.py`, відкрий [карту України](#leaflet). Для першого проходу почни з [макета](#step-2), потім простеж [один виклик](#callback-trace) і [натискання кнопки](#callback-state). Для публікації дивись [безкоштовний запуск на Render](#render-free).

Ось що вийде наприкінці (сторінка «Огляд» після того, як обрали молоко в літрах):

![Фінальний дашборд: меню товару «Молоко», одиниця L, чотири KPI-картки, вкладка «Динаміка цін» із сірими лініями ринків і помаранчевою медіаною](img/dash_final_milk.png)

!!! note "Код розділу"
    Усі файли лежать у [`projects/dash_bread/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread). **Кожен крок — окремий робочий файл** (`step_01_hello.py` … `step_09_tabs_store.py`), фінальний застосунок — `app.py` з текою `pages/`. Код на цій сторінці — саме з цих файлів: запусти крок, подивись на результат, потім читай пояснення.

Теорію — як Dash влаштований усередині, чому callbacks мають бути маленькими, що таке граф залежностей — розібрано в довіднику [«Архітектура Dash»](../reference/dash_architecture.md). Великий готовий застосунок книги з вісьмома вкладками — у розділі [«Dash-застосунок»](../intro_pandas.md#architecture). Тут — практика: що писати, в якому порядку і як перевірити, що воно працює.

| Крок | Файл | Що додаємо | Що з'являється на екрані |
|---|---|---|---|
| 1 | `step_01_hello.py` | `Dash()`, `app.run(debug=True)` | заголовок у браузері |
| 2 | `step_02_layout.py` | layout з `html` і `dcc` | меню товару й порожній графік |
| 3 | `step_03_data.py`, `data.py` | дані: знайти `data/`, прочитати один раз | меню з 33 товарів, підсумок даних |
| 4 | `step_04_figure.py`, `figures.py` | Plotly Express у `dcc.Graph`, налаштування фігури | графік «до» і «після» |
| 5 | `step_05_callback.py` | перший callback | графік змінюється з меню |
| 6 | `step_06_state.py` | кілька входів, `State`, кнопка, `PreventUpdate` | роки й кнопка «Показати» |
| 7 | `step_07_chain.py` | ланцюжок callbacks | меню одиниць залежить від товару |
| 8 | `step_08_kpi.py`, `components.py`, `assets/style.css` | KPI-картки, стилі | чотири числа над графіком |
| 9 | `step_09_tabs_store.py` | `dcc.Tabs`, `dcc.Store` | вкладки «Динаміка» і «Ринки» |
| 10 | `app.py`, `pages/` | кілька сторінок (`use_pages=True`) | меню «Огляд» / «Ціни і курс» / «Карта України» |
| 11 | `tests/` | тести callbacks і браузерний тест `dash_duo` | `pytest` зелений |
| 12 | `requirements.txt`, `Dockerfile` | деплой: gunicorn, Render, Docker | застосунок за адресою в інтернеті |

## Як влаштований застосунок { #architecture }

Перш ніж писати код, подивимось на готову архітектуру — до неї ми прийдемо за 10 кроків. Головна ідея: **Dash-код тонкий**. Читання CSV і вся робота pandas — у `data.py`, малювання — у `figures.py`, а callbacks лише беруть вибір користувача, викликають ці функції й повертають результат.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    CSV[("data/wfp_food_prices_ukr.csv<br>data/exchange-rates_ukr.csv")] --> DATA["data.py · lru_cache<br>load_prices, load_rates"]
    DATA --> FIG["figures.py<br>trend · market_bar · rate"]
    DATA --> COMP["components.py<br>KPI-картки"]
    APP["app.py · Dash(use_pages=True)<br>server = app.server"] --> STORE["dcc.Store selection<br>товар, одиниця, роки"]
    APP --> HOME["pages/home.py «Огляд»<br>фільтри, KPI, вкладки"]
    APP --> KURS["pages/kurs.py «Ціни і курс»"]
    APP --> MAP["pages/markets.py · Dash Leaflet"]
    STORE --> MAP
    HOME -- "save_selection<br>пише" --> STORE
    STORE -- "читають<br>update_kpis, update_graph" --> HOME
    STORE -- "читає<br>update_rate" --> KURS
    HOME --> FIG
    HOME --> COMP
    KURS --> FIG
    GUN["gunicorn app:server"] --> APP

    class CSV,COMP,FIG step
    class DATA success
    class APP decision
    class STORE warning
    class HOME,KURS step
    class GUN decision
```

| Файл | Відповідає за | Імпортує dash? |
|---|---|---|
| `data.py` | знайти `data/`, прочитати CSV один раз, фільтри й агрегати pandas | ні |
| `figures.py` | фігури Plotly в стилі SWD | ні (лише `plotly`) |
| `components.py` | KPI-картки з `html.Div` | так, лише `html` |
| `pages/home.py`, `pages/kurs.py`, `pages/markets.py` | layout сторінки й callbacks | так |
| `app.py` | створити `Dash`, спільний layout, `server` для gunicorn | так |

Перші два рядки таблиці можна викликати з ноутбука чи тесту без жодного сервера — саме тому тести в кроці 11 такі прості.

## Підготовка: оточення і структура { #setup }

Потрібен Python 3.11 або новіший (pandas 3 не підтримує старші). Клонуємо репозиторій книги — у ньому і код, і дані:

=== "Linux / macOS"

    ```bash
    git clone https://github.com/NikoriakViktor/data-science-visualization.git
    cd data-science-visualization/projects/dash_bread
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    ```

=== "Windows (PowerShell)"

    ```text
    git clone https://github.com/NikoriakViktor/data-science-visualization.git
    cd data-science-visualization\projects\dash_bread
    py -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    ```

    Якщо PowerShell не дає запустити `Activate.ps1` («running scripts is disabled»), один раз виконай `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` або активуй оточення з `cmd`: `.venv\Scripts\activate.bat`.

`requirements.txt` — версії, на яких перевірено весь код сторінки:

```text title="projects/dash_bread/requirements.txt"
# Залежності дашборду. Версії — ті, на яких код перевірено.
dash==4.5.2
plotly==7.2.0
pandas==3.1.2
gunicorn==27.0.1   # сервер для деплою (Linux/macOS)
dash-leaflet==1.1.3
```

Перевір, що стоїть саме Dash 4:

```bash
python -c "import dash, plotly, pandas; print(dash.__version__, plotly.__version__, pandas.__version__)"
```

```text
4.5.2 7.2.0 3.1.2
```

Структура проєкту наприкінці:

```text
data-science-visualization/
├── data/                         ← CSV книги; застосунок знаходить їх сам
│   ├── wfp_food_prices_ukr.csv
│   └── exchange-rates_ukr.csv
└── projects/dash_bread/
    ├── step_01_hello.py … step_09_tabs_store.py   ← кроки цієї сторінки
    ├── app.py                    ← фінальний застосунок
    ├── pages/
    │   ├── home.py               ← сторінка «Огляд»
    │   ├── kurs.py               ← сторінка «Ціни і курс»
    │   └── markets.py            ← Dash Leaflet
    ├── ukraine.geojson
    ├── render.yaml
    ├── data.py                   ← дані (без Dash)
    ├── figures.py                ← фігури Plotly
    ├── components.py             ← KPI-картки
    ├── assets/style.css          ← стилі, Dash підключає сам
    ├── tests/                    ← pytest
    ├── requirements.txt
    └── Dockerfile
```

## Крок 1. Перший застосунок { #step-1 }

Анна питає себе: «Що найменше має з'явитися в браузері, щоб я знала, що Dash і оточення працюють?» Відповідь — один заголовок.

Найменший Dash-застосунок — три рядки: створити `Dash`, покласти щось у `app.layout` і запустити сервер. `Dash(__name__)` — це Flask-сервер плюс React-сторінка в браузері; `__name__` підказує Dash, де шукати теку `assets/` (крок 8).

```python title="step_01_hello.py"
"""Крок 1. Найменший Dash-застосунок: один заголовок у браузері."""
from dash import Dash, html

app = Dash(__name__)
app.layout = html.H1("Хлібний кошик: ціни на хліб")

if __name__ == "__main__":
    app.run(debug=True)  # → http://127.0.0.1:8050
```

Запуск:

```bash
python step_01_hello.py
```

```text
Dash is running on http://127.0.0.1:8050/

 * Serving Flask app 'step_01_hello'
 * Debug mode: on
```

Відкрий http://127.0.0.1:8050 — у браузері заголовок. `debug=True` вмикає дві речі: **гаряче перезавантаження** (зберіг файл — сторінка оновилась сама) і **панель помилок** у правому нижньому куті браузера. Зупинити сервер — `Ctrl+C` у терміналі.

![Крок 1: у браузері лише заголовок «Хлібний кошик: ціни на хліб»](img/dash_step_01_hello.png)

!!! warning "Типова помилка: `run_server`"
    У старих підручниках сервер запускають через `app.run_server(debug=True)`. У Dash 4 цього методу вже немає:

    ```text
    dash.exceptions.ObsoleteAttributeException: app.run_server has been replaced by app.run
    ```

    Пиши `app.run(...)`. Параметри ті самі: `debug`, `port`, `host`.

## Крок 2. Layout: дерево компонентів { #step-2 }

Наступне питання Анни: «Як callback потім знайде саме це меню і саме цей графік, якщо на сторінці їх буде кілька?»

`app.layout` — це **дерево** Python-об'єктів. Модуль `html` дає звичайні HTML-теги (`html.Div`, `html.H1`, `html.P`, `html.Label`), модуль `dcc` (Dash Core Components) — інтерактивні елементи: меню, слайдери, графіки. Вкладеність задає `children`: перший аргумент `html.Div([...])` — це його `children`.

Кожен компонент, з яким потім працюватиме callback, отримує **`id`** — за ним Dash знайде, що читати і куди писати.

```python title="step_02_layout.py"
"""Крок 2. Layout — дерево компонентів: html.* для розмітки, dcc.* для інтерактиву."""
from dash import Dash, dcc, html

app = Dash(__name__)

app.layout = html.Div([
    html.H1("Хлібний кошик: ціни на хліб"),
    html.P("Марта Петрівна хоче бачити, як змінилась ціна хліба і де він найдорожчий."),
    html.Label("Товар", htmlFor="commodity"),
    dcc.Dropdown(
        id="commodity",
        options=[
            {"label": "Хліб (борошно 1 ґатунку)", "value": "Bread (first grade flour)"},
            {"label": "Хліб житній", "value": "Bread (rye)"},
            {"label": "Цукор", "value": "Sugar"},
        ],
        value="Bread (first grade flour)",
        clearable=False,
    ),
    dcc.Graph(id="trend"),  # поки порожній: графік додамо в кроці 4
])

if __name__ == "__main__":
    app.run(debug=True)
```

```bash
python step_02_layout.py
```

![Крок 2: заголовок, речення про Марту Петрівну, меню «Товар» і порожня сітка графіка](img/dash_step_02_layout.png)

Меню вже розкривається, але нічого не робить: між меню і графіком ще немає зв'язку. Порожні осі — це `dcc.Graph` без `figure`.

У `dcc.Dropdown` варіант — словник `{"label": ..., "value": ...}`: `label` бачить користувач, `value` отримає Python. Так Марта Петрівна читає «Хліб житній», а код працює з `Bread (rye)`, як у даних. Повний список компонентів — у довіднику, [розділ «Layout»](../reference/dash_architecture.md#3-layout-інтерфейс).

### Як прочитати дерево знизу вгору { #layout-tree }

— Покажи, де тут написано «Цукор».

— В `options`. А чому це слово не видно на сторінці?

— Відкрий меню. Тепер закрий. Яка властивість вирішує, що залишиться?

Думай про компонент як про об’єкт із властивостями. Розбери `step_02_layout.py` олівцем.

| Вираз | Коли виконається Python | Що отримає браузер |
|---|---|---|
| `html.Div([...])` | створить батьківський компонент | контейнер із п’ятьма дочірніми елементами в порядку списку |
| `html.Label(..., htmlFor="commodity")` | задасть зв’язок підпису з полем | назву поля. Цей зв’язок сам по собі не запускає Python |
| `options` | передасть список доступних пар | користувач читає `label`, програма отримує `value` |
| `value="Bread (first grade flour)"` | задасть початковий вибір | меню відразу показує українську назву хліба |
| `dcc.Graph(id="trend")` | відведе місце для фігури | порожню область, поки немає `figure` |

У файлі одне `html.Div` охоплює заголовок, абзац, підпис, меню і графік. Уяви, що ти обгорнув меню і підпис ще одним `html.Div`. Тепер у зовнішнього контейнера чотири безпосередні нащадки. У вкладеного — два. Адреса меню для callback лишилася `commodity.value`.

**Перевір руками.** У копії кроку 2 заміни лише `label` для цукру на «Цукор білий». Потім постав `value="Sugar"` у самому `Dropdown`. Перше редагування змінює підпис варіанта, друге вибирає його. Графік залишиться порожнім. Сусідство в `children` не створює зв’язку між компонентами.

У [документації Layout](https://dash.plotly.com/layout) зверни увагу на `children` і `style`. Вкладеність визначає структуру. `className` призначає CSS-клас, а `style={"display": "flex", "gap": "12px"}` задає стиль цьому контейнеру. Кілька елементів можуть мати той самий клас. Наші рядкові `id` мають бути унікальними в активному макеті.

У кроці 2 `app.layout = html.Div(...)` створює дерево під час імпорту модуля. Для даних, які слід підготувати при відкритті сторінки, можна присвоїти `app.layout = make_layout`. Тоді Dash викличе функцію для отримання дерева, зокрема й під час перевірки макета. Дужки у `make_layout()` одразу виконали б її. Завантаження ціни за кожним рухом повзунка — окрема задача callback.

## Крок 3. Дані: прочитати один раз { #step-3 }

Тарас питає: «Ти будеш читати CSV щоразу, коли Марта Петрівна клацне меню? А якщо файл стане в десять разів більшим?»

Тепер справжні дані. Два правила, які заощадять багато годин:

1. **Шлях до даних не залежить від того, звідки запущено скрипт.** `pd.read_csv("data/...")` шукає файл відносно поточної теки терміналу — запустиш з іншої теки, і все впаде. `find_data_dir()` іде вгору від самого файлу `data.py`, доки не знайде `data/wfp_food_prices_ukr.csv`, — так само, як ноутбуки книги.
2. **CSV читається один раз**, а не в кожному callback. `@lru_cache(maxsize=1)` запам'ятовує результат першого виклику: усі наступні `load_prices()` повертають той самий DataFrame з пам'яті.

```python title="data.py — пошук теки й завантаження"
"""Шар даних дашборду: знайти data/, прочитати CSV один раз і віддати готові таблиці.

Тут немає жодного імпорту з dash: ці функції можна викликати з ноутбука, з тестів
і з callbacks однаково.
"""
from functools import lru_cache
from pathlib import Path

import pandas as pd

PRICES_FILE = "wfp_food_prices_ukr.csv"
RATES_FILE = "exchange-rates_ukr.csv"

# ... NAMES_UA, UNITS_UA, DEFAULT_COMMODITY, DEFAULT_UNIT


def find_data_dir(start: Path | None = None) -> Path:
    """Іде вгору від цього файлу, доки не знайде теку data/ з цінами WFP."""
    here = (start or Path(__file__)).resolve()
    for folder in [here, *here.parents]:
        candidate = folder / "data"
        if (candidate / PRICES_FILE).exists():
            return candidate
    raise FileNotFoundError(
        f"Не знайдено data/{PRICES_FILE} ні поруч із {here}, ні вище. "
        "Запускай застосунок із клону репозиторію книги."
    )


@lru_cache(maxsize=1)
def load_prices() -> pd.DataFrame:
    """Ціни WFP: лише регіональні ринки (без National Average) і лише їжа."""
    df = pd.read_csv(
        find_data_dir() / PRICES_FILE,
        usecols=["date", "admin1", "market", "latitude", "longitude", "category", "commodity", "unit", "price"],
        parse_dates=["date"],
    )
    df = df[df["admin1"].notna() & (df["category"] != "non-food")]
    return df.reset_index(drop=True)
```

Одразу після читання відкидаємо зайве: `usecols` — лише 7 потрібних стовпців, `admin1.notna()` — лише регіональні ринки (рядки «National Average» закінчуються 2017 роком, про це — [розділ «National Average»](../intro_pandas.md#national-average-після-2017-року)), `category != "non-food"` — без ліків, пального й проїзду.

Для меню потрібні ще дві маленькі функції: українська назва для кожного товару і список товарів для `dcc.Dropdown`.

```python title="data.py — варіанти для меню"
def label(commodity: str) -> str:
    return NAMES_UA.get(commodity, commodity)


def commodity_options() -> list[dict]:
    """Варіанти для dcc.Dropdown: українська назва на екрані, англійська — у value."""
    names = sorted(load_prices()["commodity"].unique(), key=label)
    return [{"label": label(name), "value": name} for name in names]
```

Крок 3 бере дані з `data.py` і наповнює меню з даних, а не руками:

```python title="step_03_data.py"
"""Крок 3. Дані: читаємо CSV один раз при старті й наповнюємо меню з даних."""
from dash import Dash, dcc, html

import data

prices = data.load_prices()            # ~40 мс один раз; далі — з кешу lru_cache
first_year, last_year = data.year_bounds()

app = Dash(__name__)

app.layout = html.Div([
    html.H1("Хлібний кошик: ціни на хліб"),
    html.P(f"У даних {len(prices):,} цін на {prices['commodity'].nunique()} продуктів "
           f"з {prices['market'].nunique()} ринків, {first_year}–{last_year}.".replace(",", " ")),
    html.Label("Товар", htmlFor="commodity"),
    dcc.Dropdown(id="commodity", options=data.commodity_options(),
                 value=data.DEFAULT_COMMODITY, clearable=False),
    dcc.Graph(id="trend"),
])

if __name__ == "__main__":
    app.run(debug=True)
```

![Крок 3: «У даних 85 623 цін на 33 продукти з 27 ринків 2014–2026», меню «Товар» і порожній графік](img/dash_step_03_data.png)

🤔 **Як думаєш:** перший `load_prices()` читає CSV з диска. У скільки разів швидшим буде другий виклик, коли спрацює `lru_cache`?

1. Приблизно вдвічі — дані все одно треба скопіювати.
2. У сотню разів.
3. У десятки тисяч разів.

Скільки це коштує? Заміри на тому самому комп'ютері (три запуски):

| Операція | Час |
|---|---|
| `import pandas` | 0,26–0,28 с |
| перший `load_prices()` — читання CSV | 37–43 мс |
| повторний `load_prices()` — з кешу | 1,2–1,7 мкс |
| `select_prices("Sugar", "KG", [2014, 2026])` — фільтр | 2,7–2,9 мс |

Фільтр у пам'яті в ~14 разів швидший за читання файлу. На файлі в десятки мегабайт різниця — секунди на кожен клік.

??? success "Перевір себе"

    Варіант 3. 37–43 мс проти 1,2–1,7 мкс — це приблизно ×25 000. `lru_cache` нічого не копіює і не читає: він повертає посилання на той самий DataFrame, який уже лежить у пам'яті. Звідси й швидкість, і пастка з блоку нижче. Повторний замір 20.12.2026 дав ті самі порядки: 39–54 мс на читання, 1,6–1,9 мкс на повторний виклик.

!!! warning "`lru_cache` повертає той самий об'єкт"
    Усі виклики `load_prices()` отримують **один і той самий** DataFrame. Якщо callback зробить `df["price"] = ...` або `df.drop(..., inplace=True)`, він зіпсує дані для всіх наступних запитів і всіх користувачів. У callbacks лише фільтруй і рахуй нові таблиці (`df[mask]`, `groupby`, `assign`) — вони створюють копії. Детальніше про це — у довіднику, [«Data Flow у Dash»](../reference/dash_architecture.md#7-data-flow-у-dash).

## Крок 4. Графік Plotly у `dcc.Graph` { #step-4 }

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

## Крок 6. Кілька входів, State і кнопка { #step-6 }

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

## Крок 8. KPI-картки і стилі { #step-8 }

Марта Петрівна дивиться на лінії і каже: «Гарно, але скільки хліб коштує *зараз*? Мені на нараду треба число». Анна питає себе: «Які чотири числа Марта Петрівна прочитає за п'ять секунд — і чи можна порахувати їх з тієї самої вибірки, що й графік?»

Марті Петрівні потрібні **числа**, а не лише лінії: скільки коштує зараз, скільки додав рік, де найдорожче. Рахуємо їх у `data.py` — звичайна функція pandas, без Dash:

```python title="data.py — KPI"
def latest_by_market(prices: pd.DataFrame) -> pd.DataFrame:
    """Ціни на останню дату, від найдешевшого ринку до найдорожчого."""
    last = prices["date"].max()
    return prices[prices["date"] == last].sort_values("price")


def kpis(prices: pd.DataFrame) -> dict:
    """Чотири числа для карток: остання медіана, зміна за рік, найдорожчий ринок, к-сть ринків."""
    if prices.empty:
        return {}
    median = median_by_month(prices).set_index("date")["price"]
    last_date = median.index.max()
    year_ago = last_date - pd.DateOffset(years=1)
    change = None
    if year_ago in median.index:
        change = (median[last_date] / median[year_ago] - 1) * 100
    latest = latest_by_market(prices)
    top = latest.iloc[-1]
    return {
        "date": last_date,
        "median": float(median[last_date]),
        "change_pct": None if change is None else float(change),
        "top_market": top["market"],
        "top_price": float(top["price"]),
        "markets": int(latest["market"].nunique()),
    }
```

Картку малює `components.py` — це шматок layout, який повертає функція:

```python title="components.py"
"""Невеликі шматки інтерфейсу, які повторюються: KPI-картки."""
from dash import html

import data


def kpi_card(title: str, value: str, note: str, accent: bool = False) -> html.Div:
    return html.Div(className="kpi kpi-accent" if accent else "kpi", children=[
        html.Div(title, className="kpi-title"),
        html.Div(value, className="kpi-value"),
        html.Div(note, className="kpi-note"),
    ])


def kpi_cards(prices, unit: str) -> list:
    """Чотири картки з data.kpis(); якщо даних немає — одна картка-підказка."""
    k = data.kpis(prices)
    if not k:
        return [kpi_card("Немає даних", "—", "зміни товар або роки")]
    u = data.unit_label(unit)
    change = "—" if k["change_pct"] is None else f"{k['change_pct']:+.1f}%"
    return [
        kpi_card("Медіана по ринках", f"{k['median']:.2f} грн", f"за {u}, {k['date']:%m.%Y}"),
        kpi_card("За рік", change, "зміна медіани"),
        kpi_card("Найдорожче", k["top_market"], f"{k['top_price']:.2f} грн/{u}", accent=True),
        kpi_card("Ринків у даних", str(k["markets"]), "на останню дату"),
    ]
```

Один callback тепер має **два виходи** з тих самих відфільтрованих даних — графік і картки, — тож фільтр рахується один раз:

```python title="step_08_kpi.py — нове порівняно з кроком 7"
@app.callback(
    Output("trend", "figure"),
    Output("kpis", "children"),        # один callback — два виходи з тих самих даних
    Input("unit", "value"),
    Input("show", "n_clicks"),
    State("commodity", "value"),
    State("years", "value"),
)
def update_dashboard(unit, n_clicks, commodity, years):
    prices = data.select_prices(commodity, unit, years)
    return figures.trend_figure(prices, commodity, unit), kpi_cards(prices, unit)
```

Повний файл — [`step_08_kpi.py`](https://github.com/NikoriakViktor/data-science-visualization/blob/main/projects/dash_bread/step_08_kpi.py): layout той самий, що в кроці 7, але кожен блок отримав `className`, а над графіком з'явився `html.Div(id="kpis", className="kpis")`.

**Стилі.** Dash автоматично підключає всі `.css` і `.js` з теки `assets/` поруч із застосунком — без `<link>` і без зовнішніх CDN. Класи з CSS вмикаються через `className=` у компонентах:

```css title="assets/style.css"
/* Dash підключає всі .css з теки assets/ автоматично — без <link> і без CDN. */
:root {
  --accent: #eb6834;
  --text: #2f2e2b;
  --muted: #6b6a66;
  --line: #e3e2de;
  --bg: #faf9f7;
  /* змінні Dash 4: акцентний колір вкладок, слайдера й меню */
  --Dash-Fill-Interactive-Strong: var(--accent);
}

body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
}

.page { max-width: 1180px; margin: 0 auto; padding: 16px 24px 32px; }

.header { display: flex; align-items: baseline; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
.header h1 { font-size: 24px; margin: 8px 0; }
.nav a { margin-left: 16px; color: var(--muted); text-decoration: none; font-weight: 600; }
.nav a:hover { color: var(--accent); }

.controls {
  display: flex; gap: 16px; align-items: flex-end; flex-wrap: wrap;
  background: #fff; border: 1px solid var(--line); border-radius: 8px; padding: 12px 16px; margin: 12px 0;
}
.control { min-width: 140px; }
.control-wide { flex: 1 1 260px; }
.control label { display: block; font-size: 13px; color: var(--muted); margin-bottom: 4px; }

.button {
  background: var(--accent); color: #fff; border: 0; border-radius: 6px;
  padding: 9px 20px; font-weight: 600; cursor: pointer;
}
.button:hover { filter: brightness(0.95); }

.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin: 12px 0; }
.kpi { background: #fff; border: 1px solid var(--line); border-radius: 8px; padding: 12px 16px; }
.kpi-accent { border-left: 4px solid var(--accent); }
.kpi-title { font-size: 13px; color: var(--muted); }
.kpi-value { font-size: 26px; font-weight: 700; margin: 4px 0; }
.kpi-accent .kpi-value { color: #b84a1c; }
.kpi-note { font-size: 13px; color: var(--muted); }

.lead { max-width: 760px; }
.note { color: var(--muted); font-size: 14px; }
.footer { margin-top: 24px; color: var(--muted); font-size: 13px; }
```

`--Dash-Fill-Interactive-Strong` — змінна CSS, якою Dash 4 фарбує активну вкладку, слайдер і вибраний пункт меню (за замовчуванням — фіолетовий). Перевизначили її — і весь інтерфейс узяв помаранчевий акцент книги.

![Крок 8: панель фільтрів у білій картці, кнопка «Показати», чотири KPI — 55.82 грн, +19.6%, Khmelnytskiy (помаранчева рамка), 22 ринки — і графік динаміки](img/dash_step_08_kpi.png)

Третя відповідь: **найдорожчий хліб — у Хмельницькому, 73,35 грн/кг, при медіані 55,82**; за рік медіана зросла на 19,6%.

!!! warning "`assets/` діє на всі застосунки в теці"
    Тека `assets/` прив'язана до теки, де лежить файл із `Dash(__name__)`, а не до конкретного кроку. Тому у клонованому репозиторії стилі (світле тло, шрифт) видно вже в кроках 1–7: усі `step_*.py` лежать поруч з `assets/`. Якщо застосунок у підтеці, а стилі не підхопились — перевір, чи `assets/` лежить поруч саме з тим файлом, що створює `Dash`.

## Крок 9. Вкладки і `dcc.Store` { #step-9 }

Тепер дві «картинки» з тих самих даних: динаміка в часі і ринки на останню дату. Замість двох графіків один під одним — **вкладки** `dcc.Tabs`: значення активної вкладки (`tabs.value`) — це ще один `Input`.

Друге питання ставить Тарас: «Ти тримаєш вибір товару в змінній? А якщо дашборд одночасно відкриємо я і Марта Петрівна — я оберу олію, а в неї теж стане олія?» Хто зберігає вибір користувача, якщо його читають кілька callbacks? Глобальна змінна Python не підходить — сервер обслуговує багатьох користувачів, і вони перезаписували б вибір одне одного (про це — у довіднику, [«Anti-patterns»](../reference/dash_architecture.md#9-anti-patterns-дуже-важливо)). Для цього є **`dcc.Store`** — невидимий компонент, що тримає JSON у браузері кожного користувача:

- `save_selection` — **єдиний**, хто пише в `selection.data`;
- `update_kpis` і `update_graph` лише читають його (`Input("selection", "data")`).

```python title="step_09_tabs_store.py"
"""Крок 9. Вкладки dcc.Tabs і dcc.Store: вибір зберігається один раз, його читають кілька callbacks."""
from dash import Dash, Input, Output, State, dcc, html
from dash.exceptions import PreventUpdate

import data
import figures
from components import kpi_cards

data.load_prices()
FIRST_YEAR, LAST_YEAR = data.year_bounds()
DEFAULT = {"commodity": data.DEFAULT_COMMODITY, "unit": data.DEFAULT_UNIT,
           "years": [FIRST_YEAR, LAST_YEAR]}

app = Dash(__name__)

app.layout = html.Div(className="page", children=[
    html.H1("Хлібний кошик: куди везти хліб"),
    dcc.Store(id="selection", data=DEFAULT),   # спільний стан: що зараз обрано
    html.Div(className="controls", children=[
        html.Div([html.Label("Товар", htmlFor="commodity"),
                  dcc.Dropdown(id="commodity", options=data.commodity_options(),
                               value=data.DEFAULT_COMMODITY, clearable=False)],
                 className="control control-wide"),
        html.Div([html.Label("Одиниця", htmlFor="unit"),
                  dcc.Dropdown(id="unit", clearable=False)], className="control"),
        html.Div([html.Label("Роки", htmlFor="years"),
                  dcc.RangeSlider(id="years", min=FIRST_YEAR, max=LAST_YEAR, step=1,
                                  value=[FIRST_YEAR, LAST_YEAR],
                                  marks={y: str(y) for y in range(FIRST_YEAR, LAST_YEAR + 1, 2)})],
                 className="control control-wide"),
        html.Button("Показати", id="show", n_clicks=0, className="button"),
    ]),
    html.Div(id="kpis", className="kpis"),
    dcc.Tabs(id="tabs", value="trend", children=[
        dcc.Tab(label="Динаміка цін", value="trend"),
        dcc.Tab(label="Ринки зараз", value="markets"),
    ]),
    dcc.Loading(dcc.Graph(id="main-graph", config={"displayModeBar": False})),
])


@app.callback(
    Output("unit", "options"),
    Output("unit", "value"),
    Input("commodity", "value"),
    State("unit", "value"),
)
def update_units(commodity, current_unit):
    units = data.units_for(commodity)
    return units, current_unit if current_unit in units else units[0]


@app.callback(
    Output("selection", "data"),
    Input("unit", "value"),
    Input("show", "n_clicks"),
    State("commodity", "value"),
    State("years", "value"),
    prevent_initial_call=True,
)
def save_selection(unit, n_clicks, commodity, years):
    """Єдине місце, що пише у Store. Решта callbacks лише читають selection."""
    if not commodity or not unit:
        raise PreventUpdate
    return {"commodity": commodity, "unit": unit, "years": years}


@app.callback(Output("kpis", "children"), Input("selection", "data"))
def update_kpis(selection):
    prices = data.select_prices(selection["commodity"], selection["unit"], selection["years"])
    return kpi_cards(prices, selection["unit"])


@app.callback(Output("main-graph", "figure"), Input("tabs", "value"), Input("selection", "data"))
def update_graph(tab, selection):
    prices = data.select_prices(selection["commodity"], selection["unit"], selection["years"])
    if tab == "markets":
        return figures.market_bar_figure(prices, selection["commodity"], selection["unit"])
    return figures.trend_figure(prices, selection["commodity"], selection["unit"])


if __name__ == "__main__":
    app.run(debug=True)
```

Друга вкладка використовує нову фігуру — горизонтальні стовпці з одним акцентом:

```python title="figures.py — ринки на останню дату"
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
```

🤔 **Як думаєш:** Марта Петрівна нічого не міняє у фільтрах, лише перемикає вкладку з «Динаміка цін» на «Ринки зараз». Скільки callbacks виконає сервер?

1. Чотири, як при відкритті сторінки: одиниці, Store, KPI, графік.
2. Два: KPI і графік.
3. Один: лише графік.

Обираємо олію, вкладка «Ринки зараз»:

![Крок 9: «Олія соняшникова», л; KPI 99.65 грн, +23.1%, Kyiv city, 23 ринки; вкладка «Ринки зараз» — стовпці по ринках, найдорожчий Kyiv city помаранчевий, пунктир медіани 99.65](img/dash_step_09_tabs_store.png)

??? success "Перевір себе"

    Варіант 3. У браузері (Playwright) відкриття сторінки дало чотири запити: `unit` → `selection.data` → `kpis.children` і `main-graph.figure`. Перемикання вкладки — **один** запит, `main-graph.figure` зі зміненим `tabs.value`. `tabs.value` — вхід лише `update_graph`, а `selection.data` не змінився, тож KPI не перераховуються. Зміна товару знову дає чотири запити: ланцюжок проходить від одиниць до Store і далі до обох читачів.

`dcc.Loading` навколо графіка показує спінер, поки callback рахує. Що краще класти у `Store`: **маленький вибір** (товар, одиниця, роки — кілька десятків байтів), а не відфільтровану таблицю: `Store` їде JSON-ом між браузером і сервером при кожному виклику. Більше — у довіднику, [«Caching через dcc.Store»](../reference/dash_architecture.md#caching-кешування-через-dccstore).

!!! warning "Типова помилка: два callbacks пишуть в один Output"
    Якщо записувати `selection.data` з двох різних callbacks, у браузері з'явиться:

    ```text
    Duplicate callback outputs
    In the callback for output(s):
      out.children
    Output 0 (out.children) is already in use.
    To resolve this, set `allow_duplicate=True` on
    duplicate outputs, or combine the outputs into
    one callback function, distinguishing the trigger
    by using `dash.callback_context` if necessary.
    ```

    Найпростіше — як у кроці 9: один callback-«записувач» з кількома `Input`, а хто саме його запустив, за потреби видно з `dash.ctx.triggered_id`.

## Крок 10. Кілька сторінок { #step-10 }

Питання Тараса — «це все курс?» — заслуговує окремого екрана. Анна питає себе: «Як порівняти ціну в гривнях за кілограм і курс у гривнях за долар, якщо в них різні одиниці й різні масштаби?» Звідси ідея індексу нижче. Dash уміє кілька сторінок «з коробки»: `Dash(__name__, use_pages=True)` імпортує всі модулі з теки `pages/`, а кожен модуль реєструє себе через `dash.register_page`. Застосунок стає таким:

```python title="app.py"
"""Фінальний дашборд «Хлібний кошик»: три сторінки, спільний вибір товару в dcc.Store.

Запуск для розробки:   python app.py              → http://127.0.0.1:8050
Запуск як на сервері:  gunicorn app:server -b 0.0.0.0:8050
"""
import os

import dash
from dash import Dash, dcc, html

import data

# Дані читаємо один раз — під час імпорту, ще до першого запиту.
data.load_prices()
data.load_rates()

app = Dash(__name__, use_pages=True, title="Хлібний кошик · ціни")
server = app.server  # Flask-застосунок: саме його запускає gunicorn

app.layout = html.Div(
    className="page",
    children=[
        html.Header(
            className="header",
            children=[
                html.H1("Хлібний кошик · ціни в Україні"),
                html.Nav(
                    className="nav",
                    children=[dcc.Link(page["name"], href=page["relative_path"])
                              for page in dash.page_registry.values()],
                ),
            ],
        ),
        # Вибір товару живе тут, поза сторінками, тож переживає перехід між ними.
        dcc.Store(
            id="selection",
            storage_type="session",
            data={"commodity": data.DEFAULT_COMMODITY, "unit": data.DEFAULT_UNIT,
                  "years": list(data.year_bounds())},
        ),
        dash.page_container,
        html.Footer("Дані: WFP через HDX, курс — FAO. Регіональні ринки, роздрібні ціни, грн.",
                    className="footer"),
    ],
)

if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", 8050)))
```

Що тут важливо:

- `dash.page_container` — місце, куди Dash підставляє layout поточної сторінки;
- `dash.page_registry` — словник усіх сторінок, з нього будуємо меню `dcc.Link` (перехід без перезавантаження);
- `dcc.Store` лежить у **спільному** layout, а не на сторінці — тож вибір товару переживає перехід між сторінками; `storage_type="session"` — ще й оновлення вкладки браузера;
- `server = app.server` — Flask-застосунок для gunicorn (крок 12).

Сторінка «Огляд» — це крок 9, перенесений у модуль. Відмінності: замість `app.layout` — змінна `layout`, замість `@app.callback` — `@callback` з `dash` (у модулі сторінки немає змінної `app`), а у меню товару й слайдера — `persistence=True`, щоб після повернення з іншої сторінки вони показували те, що обрала Марта Петрівна:

```python title="pages/home.py — початок і callbacks (повний файл — у репозиторії)"
"""Сторінка «Огляд»: фільтри, KPI-картки й дві вкладки — динаміка і ринки."""
import dash
from dash import Input, Output, State, callback, dcc, html
from dash.exceptions import PreventUpdate

import components
import data
import figures

dash.register_page(__name__, path="/", name="Огляд", order=0)

FIRST_YEAR, LAST_YEAR = data.year_bounds()

# ... controls() і layout — як у кроці 9, + persistence=True у меню товару й слайдері
# ... update_units, update_kpis, update_graph — як у кроці 9, лише @callback замість @app.callback


@callback(
    Output("selection", "data"),
    Input("unit", "value"),            # товар → одиниця → Store: оновлюється одразу
    Input("show", "n_clicks"),         # роки — кнопкою
    State("commodity", "value"),
    State("years", "value"),
    prevent_initial_call=True,
)
def save_selection(unit, n_clicks, commodity, years):
    if not commodity or not unit:
        raise PreventUpdate
    return {"commodity": commodity, "unit": unit, "years": years}
```

Друга сторінка — графік ціни й курсу. Не дві осі, а **індекс** (перший спільний місяць = 100) на одній осі, як у [розібраному прикладі книги](../intro_pandas.md#practice):

```python title="pages/kurs.py"
"""Сторінка «Ціни і курс»: той самий товар, що обрано на «Огляді», проти курсу UAH/USD."""
import dash
from dash import Input, Output, callback, dcc, html

import data
import figures

dash.register_page(__name__, path="/kurs", name="Ціни і курс", order=1)

layout = html.Div([
    html.P(
        "Тарас каже: «Та це все курс долара!» Перевіряємо: ціна й курс зведені до індексу "
        "(перший спільний місяць = 100) на одній осі — без другої осі, яку легко «підкрутити».",
        className="lead",
    ),
    html.P(id="rate-note", className="note"),
    dcc.Graph(id="rate-graph", config={"displayModeBar": False}),
])


@callback(
    Output("rate-graph", "figure"),
    Output("rate-note", "children"),
    Input("selection", "data"),
)
def update_rate(selection):
    both = data.price_vs_rate(selection["commodity"], selection["unit"])
    note = (f"Товар: {data.label(selection['commodity'])}, {data.unit_label(selection['unit'])}. "
            f"Спільних місяців цін і курсу: {len(both)}. Змінити товар — на сторінці «Огляд».")
    return figures.rate_figure(both, selection["commodity"]), note
```

```python title="data.py — ціна і курс як індекси"
@lru_cache(maxsize=1)
def load_rates() -> pd.DataFrame:
    """Курс UAH/USD по місяцях (серія FAO «Local currency units per USD»)."""
    rates = pd.read_csv(
        find_data_dir() / RATES_FILE,
        usecols=["StartDate", "Element", "Months", "Value"],
        parse_dates=["StartDate"],
    )
    # у файлі дві серії FAO і рядки «Annual value» з тією самою StartDate, що й січень
    rates = rates[(rates["Element"] == "Local currency units per USD")
                  & (rates["Months"] != "Annual value")]
    return rates.rename(columns={"StartDate": "date", "Value": "uah_per_usd"})[["date", "uah_per_usd"]]


def price_vs_rate(commodity: str, unit: str) -> pd.DataFrame:
    """Медіанна ціна й курс на спільні місяці, обидва як індекс: перший місяць = 100."""
    median = median_by_month(select_prices(commodity, unit))
    median["month"] = median["date"].dt.to_period("M")
    rates = load_rates().assign(month=lambda d: d["date"].dt.to_period("M"))
    both = median.merge(rates[["month", "uah_per_usd"]], on="month", how="inner")
    if both.empty:
        return both
    both["ціна"] = both["price"] / both["price"].iloc[0] * 100
    both["курс"] = both["uah_per_usd"] / both["uah_per_usd"].iloc[0] * 100
    return both
```

🤔 **Як думаєш:** хто правий щодо хліба з борошна першого ґатунку, з грудня 2018 до січня 2026?

1. Тарас: ціна зросла приблизно так само, як курс долара.
2. Ціна зросла помітно більше, ніж курс.
3. Курс зріс більше, ніж ціна.

Запуск фінального застосунку:

```bash
python app.py
```

![Сторінка «Ціни і курс» для молока в літрах: заголовок «Ціна «Молоко» з 03.2014 зросла у 2.3 раза, курс долара — у 2.8 раза», сіра лінія курсу і помаранчева лінія ціни](img/dash_final_kurs.png)

Для хліба з борошна першого ґатунку (86 спільних місяців, 12.2018 — 01.2026) та сама сторінка каже: **ціна зросла у 2,8 раза, курс долара — у 1,5 раза**. Хліб дорожчав швидше. Яку частку зміни спричинив курс, із двох індексів визначити не можна. Для молока 2014–2017 навпаки — долар виріс більше (у 2,8 раза), ніж ціна (у 2,3).

??? success "Перевір себе"

    Варіант 2. `data.price_vs_rate("Bread (first grade flour)", "KG")` на останньому спільному місяці дає індекс ціни 282 і індекс курсу 154: ціна ×2,82, курс ×1,54. Індекси показують різні темпи зростання. А от для молока в літрах (45 місяців, 03.2014 — 12.2017) правий був би варіант 3: курс ×2,77, ціна ×2,33. Одне й те саме питання дає різні відповіді для різних товарів — тому на сторінці є меню, а не один графік.

!!! warning "Типова помилка: `register_page` поза застосунком"
    Імпорт модуля сторінки до створення `Dash(..., use_pages=True)` — наприклад, `import pages.home` у тесті чи ноутбуці — падає:

    ```text
    dash.exceptions.PageError: `dash.register_page()` must be called after app instantiation
    ```

    Сторінки імпортує сам Dash. У тестах спершу `import app`, потім `from pages import home` — як у `tests/test_callbacks.py`.

!!! warning "Типова помилка: подвійні місяці в курсі"
    У `exchange-rates_ukr.csv` дві серії FAO (`Local currency units per USD` і `Standard local currency units per USD`) і річні рядки `Annual value`, у яких `StartDate` — 1 січня, як у січневого рядка. Без фільтра за `Element` і `Months` 33 місяці трапляються у файлі двічі або тричі (63 зайві рядки), і `merge` за місяцем роздуває таблицю — на графіку з'являються стрибки-«пилки» в січні. Ми перевірили на хлібі: наївний `merge` медіанних цін із сирим файлом курсу дає **100 рядків замість 86** — 14 місяців хліба мовчки задвоїлись, без жодної помилки. Тому `load_rates()` відкидає і другу серію, і `Annual value`, а тест `test_rates_have_one_row_per_month` стежить, щоб так і лишалось.

### Третя сторінка. Карта України з Dash Leaflet { #leaflet }

— У мене двадцять два ринки, — сказала Соломія. — А точок двадцять одна.

— Який рядок ти загубила?

— От і я так подумала. А потім натиснула на Київ.

![Карта ринків України. У серпні 2026 року 22 ринки мають 21 пару координат.](img/dash_markets.png)

Запусти `python app.py` із `projects/dash_bread`. Відкрий [локальну карту](http://127.0.0.1:8050/map) у новому сеансі. Для хліба з борошна першого ґатунку за серпень 2026 року медіана становить **55,82 грн/кг**. Фіолетова точка містить два записи WFP за адресою `[50.45, 30.52]`. Це `Kyiv` за 67,53 і `Kyiv city` за 66,83 грн/кг. Кожен запис входить до медіани окремо.

#### Чи можна відняти дві точки?

— Тепер зроблю просто. Від серпневої ціни відніму липневу за тими ж координатами.

Анна виписала на полях липневі ціни. `Kyiv` — 67,53. `Kyiv city` — 65,39.

— До якого числа прикладеш серпневі 66,83?

Соломія вже написала «−0,70». Поряд з’явилося «+1,44».

— Я щойно пообіцяла Марті, що хліб подешевшав. А тепер він у мене подорожчав. І обидва рази я взяла правильні координати. **Я не знаю, чию ціну відняла.**

— Згорни карту. Прочитай мені один рядок від самого початку.

— `Kyiv city`. У липні 65,39, у серпні 66,83. Отже, плюс 1,44 грн/кг. А в `Kyiv` обидва рази 67,53. Там нуль. Спершу знайду кожному ринку його пару, тоді вже поставлю їх на карту.

— Назва ринку тут слугує **ключем зіставлення**. Ми вже вибрали один товар і одиницю. У цьому файлі для кожного такого ринку за місяць є щонайбільше одна ціна.

Тарас намалював на полях три клітинки. Червень — 50. Липень порожній. Серпень — 50.

**Що поставиш у серпневу колонку Δ?**

— Прочерк, — Соломія закрила червень пальцем. — За липень ціни немає. А якби бракувало серпневої, цього ринку взагалі не було б у серпневій таблиці.

Перевір це в `with_changes`. Функція відступає на **один календарний місяць** у межах вибраних років. Якщо вибір починається із січня, грудень попереднього року поза ним. Тоді прочерк ще не означає, що ринок пропустив звіт.

На «Огляді» вибери лише 2026 рік і хліб першого ґатунку. Відкрий карту, перемкни місяць на січень. Тепер додай 2025 рік, натисни «Показати» і знову вибери січень 2026-го. Які прочерки зникли? Вибір років браузер передає через `selection.data`. Список місяців перебудовується. Коли змінюєш тільки місяць, `show_markets` отримує нову дату й той самий вибір із `dcc.Store`. Клік по точці відкриває вже отримані від сервера ціни.

#### Збери карту по одному шару

Відкрий [pages/markets.py](https://github.com/NikoriakViktor/data-science-visualization/blob/main/projects/dash_bread/pages/markets.py) поряд із [прикладом авторів Dash Leaflet](https://github.com/emilhe/dash-leaflet). Спершу запусти цей скорочений варіант окремим файлом у `projects/dash_bread`.

```python
import json
from pathlib import Path
import dash_leaflet as dl
from dash import Dash

app = Dash(__name__)
border = json.loads(Path("ukraine.geojson").read_text(encoding="utf-8"))
app.layout = dl.Map([
    dl.GeoJSON(data=border, interactive=False),
    dl.CircleMarker(center=[50.45, 30.52], radius=9,
                    children=[dl.Tooltip("Kyiv"), dl.Popup("Kyiv · Kyiv city")]),
], center=[48.5, 31.2], zoom=5, style={"height": "65vh"})

if __name__ == "__main__":
    app.run(port=8051)
```

1. `dl.Map` задає вікно. `65vh` означає 65 % висоти вікна браузера. Якщо карта зникла, перевір висоту контейнера. У фінальній версії `bounds` вміщує Україну, а `zoomSnap` дозволяє дробовий масштаб.
2. `dl.GeoJSON` малює локальний контур України з Кримом. У GeoJSON координати йдуть як **довгота, широта**. Для `center` у Leaflet навпаки — **широта, довгота**. Підкладка працює без ключа і запитів до сервісу тайлів.
3. Коло має радіус у пікселях. Наведення відкриває `Tooltip`, натискання відкриває `Popup`. Це робить Leaflet у браузері. Щоб показати готову ціну, серверний callback не потрібен.

#### Як місяць доходить до карти

У [Dash Pages](https://dash.plotly.com/urls) спільний `selection` стоїть у нашому `app.py` поруч із `dash.page_container`. Під час переходу замінюється вміст контейнера. У `selection.data` лишаються товар, одиниця та роки. У сховищі браузера тримаємо лише ці параметри. Спільний кешований DataFrame не змінюємо запитами окремих людей.

```mermaid
flowchart TD
    A["selection.data"] --> B["available_dates"]
    B --> C["map-date.options"]
    B --> D["map-date.value"]
    D --> E["show_markets"]
    A --> E
    E --> F["market-points.children"]
    E --> G["map-title.children"]
    E --> H["map-summary.children"]
    E --> I["market-table.children"]
```

Прочитай стрілки як інструкцію з налагодження.

- `available_dates` будує пари підпису й значення. На екрані `08.2026`, у запиті `2026-08-15`. Для нового вибору беремо найсвіжіший доступний місяць у межах років. Порожня вибірка дає `([], None)`.
- `show_markets(day, selection)` отримує обидва входи. Dash бачить залежність через `map-date.value` й очікує результат першого callback. Зміна лише місяця запускає другий. Перевір, чи оновилися всі чотири виходи.
- Сервер відбирає один зріз, рахує медіану до групування, додає координати за індексом вихідного рядка і групує точки. Заміна `market-points.children` залишає контур та масштаб на місці. Якщо ціни відсутні, повертаємо порожні списки для маркерів і таблиці. `PreventUpdate` залишив би старі ціни під новим фільтром.

**Чому точки?** WFP дає координати ринків. Зафарбована область могла б створити враження, що ми знаємо ціну в кожному селі. Колір порівнює ринок із медіаною **цього місяця**. Він може змінитися навіть за сталої ціни. Для точних чисел є таблиця, доступна й без наведення миші.

## Крок 11. Тести { #step-11 }

Тарас питає: «Ти щойно змінила `data.py`. Як ти знаєш, що сторінка "Ціни і курс" досі показує 86 місяців, — знову відкриваєш браузер і клацаєш?» Анна питає себе: «А чи потрібен браузер, щоб перевірити callback?»

Callback — звичайна Python-функція: декоратор Dash реєструє її, але викликати її можна напряму, з будь-якими аргументами. Тому більшість тестів — без браузера й сервера:

```python title="tests/test_callbacks.py"
"""Callbacks — це звичайні функції: викликаємо їх напряму, без браузера."""
import importlib
from pathlib import Path

import pytest
from dash.exceptions import PreventUpdate

import app as final_app  # noqa: F401  — створює Dash(use_pages=True) і реєструє сторінки
import data
from pages import home, kurs

SELECTION = {"commodity": data.DEFAULT_COMMODITY, "unit": "KG", "years": [2014, 2026]}
STEPS = sorted(p.stem for p in Path(__file__).resolve().parents[1].glob("step_*.py"))


@pytest.mark.parametrize("name", STEPS)
def test_every_step_builds_its_layout(name):
    module = importlib.import_module(name)
    assert module.app.layout is not None


def test_step_05_callback_returns_figure_for_sugar():
    step = importlib.import_module("step_05_callback")
    fig = step.update_trend("Sugar")
    assert fig.layout.title.text.startswith("Цукор: медіана")


def test_step_06_prevent_update_when_dropdown_cleared():
    step = importlib.import_module("step_06_state")
    with pytest.raises(PreventUpdate):
        step.update_trend(1, None, [2014, 2026])
    fig, message = step.update_trend(1, "Sugar", [2024, 2026])
    assert message.startswith("Натискань: 1. Показано 2024–2026")


def test_step_07_chain_milk_in_litres():
    step = importlib.import_module("step_07_chain")
    assert step.update_units("Milk", "KG") == (["KG", "L"], "KG")
    fig = step.update_trend("L", 0, "Milk", [2014, 2026])
    assert fig.layout.title.text.startswith("Молоко: медіана 18.52 грн/л")


def test_step_08_one_callback_two_outputs():
    step = importlib.import_module("step_08_kpi")
    fig, cards = step.update_dashboard("KG", 0, data.DEFAULT_COMMODITY, [2014, 2026])
    assert len(cards) == 4
    assert fig.layout.title.text.startswith("Хліб (борошно 1 ґатунку)")


def test_step_09_store_and_tabs():
    step = importlib.import_module("step_09_tabs_store")
    selection = step.save_selection("L", 1, "Oil (sunflower)", [2014, 2026])
    fig = step.update_graph("markets", selection)
    assert fig.layout.title.text.startswith("Найдорожче — Kyiv city: 109.64 грн/л")


def test_units_chain_keeps_valid_unit_and_resets_invalid():
    assert home.update_units("Milk", "L") == (["KG", "L"], "L")
    assert home.update_units("Sugar", "L") == (["KG"], "KG")


def test_save_selection():
    assert home.save_selection("L", 3, "Milk", [2014, 2017]) == {
        "commodity": "Milk", "unit": "L", "years": [2014, 2017]}
    with pytest.raises(PreventUpdate):
        home.save_selection(None, 1, "Milk", [2014, 2017])


def test_kpi_cards_values():
    cards = home.update_kpis(SELECTION)
    values = [card.children[1].children for card in cards]
    assert values == ["55.82 грн", "+19.6%", "Khmelnytskiy", "22"]


def test_kpi_cards_without_data():
    cards = home.update_kpis({"commodity": "Sugar", "unit": "KG", "years": [2030, 2031]})
    assert cards[0].children[0].children == "Немає даних"


def test_tabs_switch_figure():
    trend = home.update_graph("trend", SELECTION)
    markets = home.update_graph("markets", SELECTION)
    assert trend.layout.title.text.startswith("Хліб (борошно 1 ґатунку): медіана 55.82")
    assert markets.layout.title.text.startswith("Найдорожче — Khmelnytskiy: 73.35")


def test_rate_page():
    fig, note = kurs.update_rate(SELECTION)
    assert "Спільних місяців цін і курсу: 86" in note
    assert fig.layout.title.text.startswith("Ціна «Хліб (борошно 1 ґатунку)» з 12.2018")


def test_three_pages_registered():
    import dash
    assert [p["path"] for p in dash.page_registry.values()] == ["/", "/kurs", "/map"]
```

`tests/conftest.py` додає теку застосунку в `sys.path`, а `tests/test_data.py` перевіряє шар даних окремо (пошук `data/`, кеш, одиниці, KPI, курс без подвійних місяців).

Один тест варто прогнати в **справжньому браузері** — він ловить те, чого не видно з Python: помилки JavaScript, неправильні `id`, ланцюжок callbacks. Для цього Dash має фікстуру `dash_duo` (пакет `dash[testing]`): вона запускає сервер, відкриває Chrome через Selenium і закриває все після тесту.

```python title="tests/test_ui.py"
"""Один браузерний тест через dash_duo: справжній сервер + Chrome.

Потрібні `pip install "dash[testing]"` і Chrome з chromedriver у PATH.
Без chromedriver тест пропускається, а решта тестів працює.
"""
import shutil

import pytest

pytestmark = pytest.mark.skipif(shutil.which("chromedriver") is None,
                                reason="chromedriver не знайдено в PATH")


def test_choose_milk_in_litres(dash_duo):
    from app import app

    dash_duo.start_server(app)
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "Хліб (борошно 1 ґатунку)", timeout=20)

    # у меню 33 товари: «Молоко» нижче видимої частини, тож спершу шукаємо його пошуком
    dash_duo.find_element("#commodity").click()
    dash_duo.find_element(".dash-dropdown-search").send_keys("Молоко")
    dash_duo.find_element(".dash-dropdown-option").click()     # єдиний варіант після пошуку
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "Молоко", timeout=20)
    dash_duo.select_dcc_dropdown("#unit", value="L")
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "грн/л", timeout=20)

    dash_duo.find_element("#tabs .tab:nth-child(2)").click()   # «Ринки зараз»
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "Найдорожче — Kirovohrad", timeout=20)
    assert dash_duo.get_logs() == []
```

Запуск з теки `projects/dash_bread`:

```bash
pip install pytest "dash[testing]"
pytest tests -q
```

Без `chromedriver` браузерний тест пропускається (`s`), решта проходять:

```text
..................................s                                      [100%]
34 passed, 1 skipped
```

З Chrome і `chromedriver` у `PATH` (`--headless` — без вікна браузера):

```bash
pytest tests -q --headless
```

Якщо браузерний тест теж пройде, буде 35 успішних тестів. У `tests/test_markets.py` перевір окремо дві київські ціни, порожній період і зміну одиниці.

!!! tip "`select_dcc_dropdown` і довгі меню"
    Помічник `dash_duo.select_dcc_dropdown("#commodity", value="Молоко")` клікає варіант у розкритому меню. У меню з 33 товарів «Молоко» нижче видимої частини, і Selenium падає з `ElementClickInterceptedException: element click intercepted`. Тому тест спершу вводить назву в поле пошуку меню (`.dash-dropdown-search`) і клікає єдиний варіант, що лишився.

## Крок 12. Деплой { #step-12 }

Марта Петрівна питає: «А можна посилання, щоб я відкрила це з телефона перед рейсом?» Анна питає себе: «Чим сервер, що працює в мене в терміналі, відрізняється від сервера, якому можна довірити інтернет?»

`python app.py` — сервер для розробки: один процес, `debug=True`, не для інтернету. На сервері Dash запускають через **gunicorn** — WSGI-сервер із кількома процесами-воркерами. Йому потрібен Flask-об'єкт, тому в `app.py` є рядок `server = app.server`:

```bash
gunicorn app:server --bind 0.0.0.0:8050 --workers 2
```

`app:server` означає «модуль `app.py`, змінна `server`». Кожен воркер — окремий процес зі своєю копією даних: два воркери — два DataFrame у пам'яті (таблиця цін займає ~9 МБ, тож це не проблема; на гігабайтних даних — уже проблема). gunicorn працює на Linux і macOS; на Windows перевіряй через `python app.py` або в WSL.

### Безкоштовний запуск на Render { #render-free }

— Я закрию ноутбук. У вас карта залишиться?

— Дай мені посилання. Перевіримо з телефона.

Для навчального показу достатньо одного сервісу на плані `Free`. У репозиторії є [готовий Blueprint](https://github.com/NikoriakViktor/data-science-visualization/blob/main/projects/dash_bread/render.yaml). Це опис середовища і команд для Render. Скористайся **одним** із двох способів, щоб не створити два сервіси.

1. Зроби fork репозиторію книги у своєму GitHub. Переконайся, що потрібна гілка містить `projects/dash_bread/render.yaml` та обидва CSV у `data/`.
2. У [Render Dashboard](https://dashboard.render.com/) обери **New → Blueprint**, підключи fork і вибери гілку. У **Blueprint Path** вкажи `projects/dash_bread/render.yaml`. Шлях рахується від кореня репозиторію.
3. Перевір, що створюється один Web Service на плані **Free**. За потреби зміни назву сервісу в YAML. Застосуй конфігурацію, дочекайся статусу Live і скопіюй видану адресу `onrender.com`.
4. Відкрий адресу з `/map` у приватному вікні телефона. Зміни місяць, відкрий Київ, звір обидві ціни. Якщо відкривається лише заголовок, перевір журнали сервісу і відповіді `/_dash-update-component`.

За [умовами Free](https://render.com/docs/free) вебсервіс засинає після 15 хвилин без вхідного трафіку. Перше відкриття може зайняти близько хвилини. 750 безкоштовних годин на календарний місяць спільні для робочого простору. Є окремі ліміти збірки й трафіку. Для заняття відкрий сторінку заздалегідь. Локальні зміни файлів не зберігаються гарантовано, тому оновлюй CSV через репозиторій. Дивись [Blueprints](https://render.com/docs/infrastructure-as-code) і [формат YAML](https://render.com/docs/blueprint-spec).

#### Альтернатива. Налаштувати Web Service вручну

Застосунок читає `data/` з кореня репозиторію, тож хостинг має бачити весь репозиторій, а не лише теку `projects/dash_bread`. Що потрібно від репозиторію: `projects/dash_bread/` (код, `requirements.txt`), `data/wfp_food_prices_ukr.csv` і `data/exchange-rates_ukr.csv`.

1. Запуш репозиторій (свій fork книги) на GitHub.
2. На [render.com](https://render.com) → **New → Web Service** → обери репозиторій.
3. Заповни поля (назви полів в інтерфейсі Render можуть трохи відрізнятися):

    | Поле | Значення |
    |---|---|
    | Language | `Python 3` |
    | Root Directory | порожньо (корінь репозиторію — щоб було видно `data/`) |
    | Build Command | `pip install -r projects/dash_bread/requirements.txt` |
    | Start Command | `gunicorn --chdir projects/dash_bread app:server --bind 0.0.0.0:$PORT --workers 1 --threads 2 --timeout 90 --no-control-socket` |
    | Instance Type | `Free` |

4. **Create Web Service**. Render збере застосунок і дасть адресу вигляду `https://<назва>.onrender.com`.

`--chdir projects/dash_bread` — gunicorn перейде в теку застосунку, щоб `import app`, `pages/` і `assets/` знайшлися; значення змінної середовища `PORT` Render підставляє сам. Безкоштовний сервіс засинає, коли довго немає запитів, і перший запит після паузи відповідає повільно — для демо Марті Петрівні це нормально, для щоденної роботи — ні.

Перевір команду запуску локально з **кореня** репозиторію — так само, як її виконає Render:

```bash
gunicorn --chdir projects/dash_bread app:server --bind 127.0.0.1:8050
```

### Docker

Той самий застосунок у контейнері — для будь-якого хостингу, що приймає Docker-образи. Образ збирається з **кореня** репозиторію, бо `data/` лежить вище за `projects/dash_bread`:

```dockerfile title="projects/dash_bread/Dockerfile"
# Збирати з КОРЕНЯ репозиторію, щоб у контекст потрапила тека data/:
#   docker build -f projects/dash_bread/Dockerfile -t dash-bread .
#   docker run --rm -p 8050:8050 dash-bread
FROM python:3.12-slim

WORKDIR /app
COPY projects/dash_bread/requirements.txt projects/dash_bread/requirements.txt
RUN pip install --no-cache-dir -r projects/dash_bread/requirements.txt

# лише два CSV, які читає застосунок, а не всю теку data/ (у ній є файл на 32 МБ)
COPY data/wfp_food_prices_ukr.csv data/exchange-rates_ukr.csv data/
COPY projects/dash_bread projects/dash_bread

WORKDIR /app/projects/dash_bread
ENV PORT=8050
EXPOSE 8050
CMD ["sh", "-c", "gunicorn app:server --bind 0.0.0.0:${PORT} --workers 2"]
```

```bash
docker build -f projects/dash_bread/Dockerfile -t dash-bread .
docker run --rm -p 8050:8050 dash-bread       # → http://127.0.0.1:8050
```

Усередині контейнера `find_data_dir()` іде вгору від `/app/projects/dash_bread/data.py` і знаходить `/app/data` — та сама логіка, що й на твоєму комп'ютері.

### Що перевірити перед показом

- [ ] `pytest tests -q` — зелений;
- [ ] `gunicorn app:server` стартує, `GET /` і `GET /_dash-layout` повертають 200;
- [ ] у браузері немає червоних помилок у консолі (F12 → Console);
- [ ] у `app.run(...)` для продакшну немає `debug=True` — gunicorn його й не викликає, бо `app.run` стоїть під `if __name__ == "__main__"`.

## Помилки та проблеми { #problems }

| Проблема | Причина | Виправлення |
|---|---|---|
| `ObsoleteAttributeException: app.run_server has been replaced by app.run` | код зі старого підручника, Dash 4 | `app.run(debug=True)` |
| `FileNotFoundError` на `read_csv("data/...")` | шлях відносно поточної теки терміналу | шукай `data/` від `__file__`, як `find_data_dir()` |
| графік не оновлюється, у браузері «ID not found in layout» | одруківка в `id` або компонент створюється пізніше іншим callback | виправ `id`; для динамічних компонентів — `suppress_callback_exceptions=True` |
| «Duplicate callback outputs» | два callbacks пишуть в одну властивість | один callback з кількома `Input`, `ctx.triggered_id`; або `allow_duplicate=True` |
| аргументи «переплутались» | порядок параметрів функції не збігається з порядком `Input`/`State` у декораторі | спершу всі `Input`, потім `State` — у тому самому порядку |
| кожен клік — секунди очікування | CSV читається в callback | читати один раз: `lru_cache` або на рівні модуля; у callback лише фільтр |
| дані «самі» змінились після кількох кліків | callback змінив DataFrame з кешу на місці | у callbacks лише `df[mask]`, `assign`, `groupby` — нові об'єкти |
| графік порожній одразу після старту | `prevent_initial_call=True`, а початкової `figure` немає | поклади фігуру в layout або прибери `prevent_initial_call` |
| акцентна лінія під сірими | `px.line` на понад 1000 рядках малює WebGL поверх SVG | `render_mode="svg"` |
| `add_vline` / `add_hline` не видно з `template="simple_white"` | у шаблоні `shapedefaults` має `line.width = 0`, лінії без явної товщини стають невидимими | явно задай `line_width=` (у `figures.py` — `line_width=1.5`) |
| «пилка» в січні на графіку курсу | річні рядки `Annual value` і друга серія FAO в `exchange-rates_ukr.csv` | фільтр за `Element` і `Months != "Annual value"` |
| `PageError: dash.register_page() must be called after app instantiation` | модуль сторінки імпортовано до `Dash(use_pages=True)` | спершу `import app`, потім сторінки |
| стилі не застосувались | `assets/` не поруч із файлом, що створює `Dash` | перенеси `assets/` або задай `assets_folder=` |
| `ElementClickInterceptedException` у `dash_duo` | варіант меню поза видимою частиною списку | ввести текст у `.dash-dropdown-search`, потім клікнути варіант |
| на Render «ModuleNotFoundError: No module named 'app'» | gunicorn стартує з кореня репозиторію | `gunicorn --chdir projects/dash_bread app:server ...` |

## Підсумок

| Поняття | Що запам'ятати |
|---|---|
| `Dash(__name__)`, `app.run(debug=True)` | сервер Flask + сторінка React; `debug` — гаряче перезавантаження й панель помилок |
| layout | дерево `html.*` і `dcc.*`; `id` — адреса для callbacks |
| дані | шлях від `__file__`, читання один раз (`lru_cache`), у callbacks — лише фільтр |
| фігура | Plotly Express + `update_traces`/`update_layout`/`add_annotation`; заголовок-висновок з даних |
| callback | `Output` ← функція ← `Input`; `State` читається, але не запускає |
| `prevent_initial_call`, `PreventUpdate` | не рахувати на старті; «нічого не змінюй» |
| ланцюжок | вихід одного callback — вхід іншого; Dash стежить за порядком сам |
| `dcc.Tabs`, `dcc.Store` | вкладка — ще один `Input`; `Store` — стан користувача в браузері |
| сторінки | `use_pages=True`, `register_page`, `page_container`, `@callback` у модулях |
| тести | callbacks — звичайні функції; `dash_duo` — один браузерний тест |
| деплой | `server = app.server`, `gunicorn app:server`, Render або Docker |

**Що далі:** Streamlit — інший підхід до того самого дашборду (скрипт перезапускається згори донизу замість callbacks), довідник — [«Streamlit»](../reference/streamlit.md); а щоб дані не жили в CSV — [DuckDB і data lake](../intro_duckdb.md). Наступна сторінка в меню — [Практика](../practice/index.md): короткі ноутбуки із задачами до розділів 1–5, якщо хочеш закріпити pandas, графіки й SQL на тих самих даних.

## 🧭 Перевір розуміння { #check }

Дашборд працює, і тепер питання ставлять ті, для кого його робили. Спробуй відповісти сам, перш ніж розгорнути відповідь.

**1. Тарас:** «Навіщо `State`? Чому не зробити все `Input` — хай графік оновлюється сам?»

??? success "Відповідь"

    `Input` запускає callback на кожну зміну, `State` лише читається в момент виклику. Зі слайдером як `Input` графік перераховувався б на кожен проміжний рік, а Марта Петрівна бачила б миготіння. У кроці 6 зміни меню й слайдера без кліку не дали жодного запиту до сервера — рахунок іде лише тоді, коли користувач сказав «Показати».

**2. Марта Петрівна:** «Чому в тебе медіана, а не середня ціна? Середню я хоч розумію».

??? success "Відповідь"

    Бо один ринок із дивною ціною тягне середню за собою. Для цукру у квітні 2022 Херсон з 64,69 грн/кг підняв середнє до 29,50, тоді як медіана лишилась 27,74 — ціна 20 інших ринків. Середня показала б подорожчання по всій країні, якого не було.

**3. Тарас:** «Чому вибір товару лежить у `dcc.Store`, а не в глобальній змінній? Змінна ж простіша».

??? success "Відповідь"

    У межах одного процесу обидва користувачі бачать ту саму глобальну змінну. Тарас вибрав олію, а вибір змінився й у Марти Петрівни. Кожен воркер gunicorn має власну копію змінної, тож наступний запит може потрапити до процесу з іншим значенням. `dcc.Store` зберігає вибір у браузері й передає його колбеку, який читає `data` через `Input` або `State`.

**4. Анна сама себе:** «Чому `update_trend` спрацював, хоча одиниця лишилась `KG`?»

??? success "Відповідь"

    Dash не порівнює старе й нове значення: якщо callback **записав** `unit.value`, усі, хто від нього залежить, запускаються. У браузері на зміну «Цукор» → «Рис» — два запити, і заголовок змінився на рис. Тому ланцюжок і працює: графік завжди отримує свіжий товар, навіть коли одиниця та сама.

**5. Марта Петрівна:** «Ти показала, що хліб дорожчає швидше за долар. Чому я маю вірити, що це не "підкручений" графік?»

??? success "Відповідь"

    Ціна й курс зведені до індексу (перший спільний місяць = 100) на одній осі — без другої осі, масштаб якої можна обрати так, щоб лінії збіглися або розійшлися. Числа на сторінці рахуються з даних (`price_vs_rate`), а тест `test_rate_page` стежить, щоб спільних місяців лишалось 86, — задвоєні місяці курсу (100 рядків замість 86) зламали б і графік, і тест.

## Практика { #practice }

Окремого практичного ноутбука до цього розділу немає: практика тут — змінити сам дашборд у `projects/dash_bread/`.

**Завдання.** Тарас пропонує: «Покажи ще, де хліб **найдешевший** — там я куплю на всі гроші фонду, а довезу туди, де найдорожчий». Додай п'яту KPI-картку «Найдешевше» на сторінку «Огляд». Для хліба першого ґатунку в кілограмах, усі роки, вона має показати **Dnipropetrovsk, 40.81 грн/кг** (серпень 2026).

??? tip "Підказка"

    `data.latest_by_market()` вже сортує ринки від найдешевшого до найдорожчого: найдорожчий — `latest.iloc[-1]`, отже найдешевший — `latest.iloc[0]`. Додай два ключі у словник `data.kpis()` і ще один `kpi_card(...)` у `components.kpi_cards()`; callbacks міняти не треба — вони вже повертають увесь список карток.

    Після зміни `pytest tests -q` покаже два червоні тести: `test_kpi_cards_values` і `test_step_08_one_callback_two_outputs` перевіряють, що карток рівно чотири. Це тести роблять свою роботу: онови в них очікування. Ми перевірили цей шлях: `home.update_kpis(...)` повертає п'яту картку `['Найдешевше', 'Dnipropetrovsk', '40.81 грн/кг']`.

## Маєвтика Сократа. Що змінилося на ринку? { #socratic-map }

— Учора ця точка була зелена, а сьогодні помаранчева. Подорожчало, — сказав Тарас.

— Ти перемкнув місяць, — нагадала Соломія. — Скільки було гривень?

— Припустімо, п’ятдесят.

— А медіана?

— П’ятдесят п’ять.

— Залиш ціну п’ятдесят. Яку медіану треба взяти, щоб точка змінила колір?

**Зупинись і назви число, перш ніж читати далі.**

— Сорок п’ять. Стривай. Я ще навіть не подивився на другу ціну.

— То що ти тепер перевіриш?

Тарас відкрив обидва місяці й виписав поруч назву ринку, одиницю і дві ціни. Потім повернувся до списку ринків.

— А якщо цього разу ціни надіслали зовсім інші міста?

Марта Петрівна затрималася біля дошки.

— О дев’ятій я погоджую закупівлю. Якщо ви ще не звірили ринки, що я побачу на екрані?

— Можу прибрати колір, — запропонував Тарас.

— І як я відрізню ринок, де ціна не змінилась, від того, звідки ви ще чекаєте відповідь?

**Спробуй написати обидва підписи.** У першому випадку маємо дві ціни по 50 гривень за кілограм. У другому відома тільки перша ціна.

— «Було 50, стало 50 грн/кг» і «Чекаємо другу ціну», — прочитав Тарас. — А в другому я ще поставлю час останнього дзвінка.

— Домовилися. Вранці почну з тих, кому треба передзвонити.

Соломія повернулася до Тарасового запитання про міста.

— Згадаймо [Миколаїв і медіану](../01a_statistics.ipynb). Що зробиш, якщо в липні й серпні по двадцять два ринки?

— Двадцять два й двадцять два… Я хотів сказати, що всі на місці. А якщо один зник, а інший додався?

Він виписав назви у два стовпці й з’єднав однакові.

— Для хліба першого ґатунку в серпні 2026-го маю всі 22 пари. А якщо таких ліній не буде зовсім, я зможу порівняти дві медіани. Як змінилася ціна хоча б на одному конкретному ринку, з них не довідаюся.

**Перевір у `projects/dash_bread`.** Для одного товару й одиниці порівняй множини назв. Потім заміни в одному списку одну назву вигаданою. Яка перевірка тепер помітить зміну?

```python
import data

quotes = data.select_prices(data.DEFAULT_COMMODITY, "KG", [2026, 2026])
july = set(quotes.loc[quotes.date.dt.month == 7, "market"])
august = set(quotes.loc[quotes.date.dt.month == 8, "market"])
print(len(july), len(august), len(july & august))
print(july - august, august - july)
```

— А пам’ятаєш нашу каву об одинадцятій? — запитав Тарас. — Давай у суботу знову. Цього разу без ноутбука.

— А як ти знатимеш, що я вже там?

— Я прийду о пів на одинадцяту.

Соломія сховала усмішку за горнятком.

Увечері з фронту прийшло голосове. Чотири секунди. Дзенькнула ложечка об металеве горнятко.

> **Максим**  
> Тепер моя черга. Чуєш?

Анна піднесла телефон ближче до чайника й натиснула запис.

## Документація { #docs }

- [Basic Callbacks](https://dash.plotly.com/basic-callbacks) — `Input`, `Output`, `State`, кілька виходів і початковий виклик callback.
- [Advanced Callbacks](https://dash.plotly.com/advanced-callbacks) — `PreventUpdate`, `no_update`, `prevent_initial_call`, `ctx.triggered_id` і як Dash впорядковує ланцюжки.
- [Sharing Data Between Callbacks](https://dash.plotly.com/sharing-data-between-callbacks) — чому не глобальні змінні і як працює `dcc.Store`.
- [Multi-Page Apps](https://dash.plotly.com/urls) — `use_pages=True`, `register_page`, `page_container`.
- [Dash Testing](https://dash.plotly.com/testing) — фікстура `dash_duo` і браузерні тести.
- [WebGL vs SVG](https://plotly.com/python/webgl-vs-svg/) — коли Plotly малює `scattergl` і чим це загрожує порядку трас.

### Інші джерела

- Dash: [документація](https://dash.plotly.com/), [dcc.Store](https://dash.plotly.com/dash-core-components/store), [External Resources (`assets/`)](https://dash.plotly.com/external-resources), [Deployment](https://dash.plotly.com/deployment)
- Plotly: [Plotly Express](https://plotly.com/python/plotly-express/), [Styling Plotly Express](https://plotly.com/python/styling-plotly-express/), [Hover text and formatting](https://plotly.com/python/hover-text-and-formatting/)
- Деплой: [gunicorn](https://gunicorn.org/), [Render — Deploy a Python web app](https://render.com/docs/deploy-flask)
- Сторітелінг: Cole Nussbaumer Knaflic, *Storytelling with Data: Let's Practice!* (Wiley, 2019)
- Дані: [HDX — Ukraine Food Prices (WFP)](https://data.humdata.org/dataset/wfp-food-prices-for-ukraine), [HDX — Ukraine](https://data.humdata.org/group/ukr); опис файлів — [`data/README.md`](https://github.com/NikoriakViktor/data-science-visualization/blob/main/data/README.md)

## Далі

[Етика даних. Я ж прибрала імена](../06_ethics.ipynb). Анна готує слайд для правління. Тарас упізнає родину, хоча не бачить жодного імені.
