# Dash Python: дашборд на Plotly з нуля за 12 кроків

**Коротко.** Дашборд на Dash складається з двох частин: `app.layout` описує, що є на сторінці, а функції з `@app.callback` змінюють її після дій користувача. Графік Plotly вставляють у `dcc.Graph`. Тут 12 кроків від першого застосунку до кількох сторінок, тестів і деплою.

— Я натиснула на Чернівці, — сказала Марта Петрівна.

— І що сталося?

— Нічого. Я тому й телефоную.

Соломія відкрила листування. Під учорашнім знімком зі Streamlit Анна надіслала ескіз карти. Марта Петрівна натискала на ескіз.

— От якби я могла відкрити карту й сама подивитися, скільки там коштує хліб. І щоб молоко, яке я вибрала на попередній сторінці, не перетворювалося знову на хліб.

Анна записала три питання. **Що є на екрані? Що має змінитися? Що має залишитися?** Перше приведе нас до `layout`, друге до `callback`, третє до спільного стану сторінок.

Якщо вже запустив `app.py`, відкрий [карту України](dash_10_pages.md#leaflet). Для першого проходу почни з [макета](dash_02_layout.md#step-2), потім простеж [один виклик](dash_05_callback.md#callback-trace) і [натискання кнопки](dash_06_state.md#callback-state). Для публікації дивись [безкоштовний запуск на Render](dash_12_deploy.md#render-free).

Ось що вийде наприкінці (сторінка «Огляд» після того, як обрали молоко в літрах):

![Фінальний дашборд: меню товару «Молоко», одиниця L, чотири KPI-картки, вкладка «Динаміка цін» із сірими лініями ринків і помаранчевою медіаною](img/dash_final_milk.png)

!!! note "Код розділу"
    Усі файли лежать у [`projects/dash_bread/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread). **Для перших дев’яти кроків є окремі файли** (`step_01_hello.py` … `step_09_tabs_store.py`), фінальний застосунок — `app.py` з текою `pages/`. Код у цьому розділі — саме з цих файлів: запусти крок, подивись на результат, потім читай пояснення.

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

## Уроки розділу

- [1. Dash і Plotly з нуля за 12 уроків. Перший застосунок](#step-1)
- <span id="step-2"></span><span id="layout-tree"></span>[2. Dash layout і дерево компонентів](dash_02_layout.md)
- <span id="step-3"></span>[3. Як завантажувати дані CSV у Dash](dash_03_data.md)
- <span id="step-4"></span>[4. Графік Plotly у Dash через dcc.Graph](dash_04_graph.md)
- <span id="step-5"></span><span id="callback-trace"></span>[5. Перший callback у Dash. Input та Output](dash_05_callback.md)
- <span id="step-6"></span><span id="callback-state"></span>[6. Dash State і Input. Оновлення за кнопкою](dash_06_state.md)
- <span id="step-7"></span>[7. Ланцюжок callbacks і залежні фільтри Dash](dash_07_chain.md)
- <span id="step-8"></span>[8. Картки KPI та CSS у Dash](dash_08_kpi.md)
- <span id="step-9"></span>[9. Вкладки й спільні дані в dcc.Store](dash_09_store.md)
- <span id="step-10"></span><span id="leaflet"></span>[10. Dash Pages і карта України з Dash Leaflet](dash_10_pages.md)
- <span id="step-11"></span>[11. Тести Dash для даних, callbacks та інтерфейсу](dash_11_tests.md)
- <span id="step-12"></span><span id="render-free"></span><span id="problems"></span><span id="check"></span><span id="practice"></span><span id="socratic-map"></span><span id="docs"></span>[12. Публікація Dash на Render і запуск у Docker](dash_12_deploy.md)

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
    ├── step_01_hello.py … step_09_tabs_store.py   ← кроки цього розділу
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

---

**Перевір самостійно.** Запусти «Хлібний кошик» локально. Перевір, що побачить Марта після зупинки сервера та оновлення сторінки в браузері.

[2. Dash layout і дерево компонентів](dash_02_layout.md) →
