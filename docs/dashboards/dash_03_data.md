# Як завантажувати дані CSV у Dash

Урок 3/12 · [Підготовка](dash.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

У папці проєкту виконай `python step_03_data.py`.

## Крок 3. Дані: прочитати один раз { #step-3 }

— Прочитаю таблицю один раз і видалю все, крім хліба.

— А Тарас після тебе вибере молоко, — сказала Анна.

Соломія перечитала слово «видалю».

— Звідки я тоді дістану молоко? Знову відкрию файл? То що я виграла?

Анна зняла з полиці теку.

— Дай мені сторінку з цінами на хліб, а теку залиш тут.

— Отже, всю таблицю тримаю напохваті. Для кожного запиту беру окрему вибірку.

— Збереження результату читання для наступних викликів називається **кешуванням**.

Соломія записала перевірку. Після запиту про хліб кількість рядків у спільній таблиці має лишитися такою самою.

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

---

**Перевір самостійно.** Підготуй таблицю цін WFP для повторних запитів. Перевір, чи фільтрація одного товару змінює початковий набір даних.

← [2. Dash layout і дерево компонентів](dash_02_layout.md) · [4. Графік Plotly у Dash через dcc.Graph](dash_04_graph.md) →
