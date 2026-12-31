# Dash Pages і карта України з Dash Leaflet

Урок 10/12 · [Підготовка](dash.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

У папці проєкту виконай `python app.py`.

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

---

**Перевір самостійно.** Відкрий карту областей України, зміни місяць і простеж, як вибір доходить до шару GeoJSON. Як позначити область без ціни?

← [9. Вкладки й спільні дані в dcc.Store](dash_09_store.md) · [11. Тести Dash для даних, callbacks та інтерфейсу](dash_11_tests.md) →
