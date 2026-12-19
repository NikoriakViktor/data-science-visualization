# Streamlit: дашборд для Марти Петрівни крок за кроком

!!! note "📖 Історія · один екран"
    Ноутбуки розділів 1–5 — робочий стіл Ліни. Марта Петрівна їх не відкриватиме. Їй потрібен **один екран**, де за хвилину видно три речі: скільки зараз коштує хліб, де він дорожчає найшвидше і чи можна цьому вірити. А якщо Тарас спитає «а олія?» — вибрати інший товар і отримати ту саму відповідь для нього.

    Ліна вирішує зібрати цей екран на **Streamlit**: це звичайний Python-скрипт, який стає вебсторінкою. Ніякого HTML, ніяких callbacks — лише `st.title`, `st.metric`, `st.plotly_chart` згори донизу.

На цій сторінці ми з порожньої папки збираємо дашборд «Хліб по областях» на даних книги (`data/wfp_food_prices_ukr.csv`) і доводимо його до деплою. Кожен крок — окремий робочий файл у [`projects/streamlit_bread/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/streamlit_bread): запусти його, подивись, що змінилось, і лише тоді читай пояснення.

Ось що вийде наприкінці:

![Фінальний застосунок: фільтри зліва, три KPI і стовпчики зміни ціни хліба за областями, Херсонська +149,7%](img/st_app_regions.png)

Відповідь, яку дашборд дає Марті Петрівні з налаштуваннями за замовчуванням (хліб із борошна першого ґатунку, 2021 → 2025): **хліб подорожчав у середньому на 93,6 %, найшвидше — у Херсонській (+149,7 %), Хмельницькій (+148,1 %) і Львівській (+133,7 %) областях**. Донецька, Луганська й Одеська випадають з порівняння: за 2025 рік у WFP немає їхніх цін.

Теорію не повторюємо — для неї є довідники: [Streamlit: усі функції](../reference/streamlit.md) і [Streamlit від нуля](../reference/streamlit_zero_to_hero.md) на іншому датасеті. Тут — практика на даних книги.

## Що будуємо { #plan }

| Крок | Файл | Тема | Що з'являється |
|---|---|---|---|
| 1 | `step_01_hello.py` | оточення і запуск | заголовок і підпис |
| 2 | `step_02_rerun.py` | **модель перезапуску** | слайдер року і лог у терміналі |
| 3 | `step_03_cache.py` | дані й `st.cache_data` | таблиця цін, CSV читається один раз |
| 4 | `step_04_filters.py` | фільтри в бічній панелі | товар, області, період |
| 5 | `step_05_kpi.py` | KPI `st.metric` | три картки з дельтою |
| 6 | `step_06_charts.py` | графіки Plotly | динаміка і стовпчики за областями |
| 7 | `step_07_table.py` | таблиця і CSV | `column_config`, `st.download_button` |
| 8 | `step_08_layout.py` | макет | вкладки й колонки, широка сторінка |
| 9 | `step_09_state.py` | **стан** | кнопка «Скинути фільтри» |
| 10 | `streamlit_app.py`, `app_pages/` | кілька сторінок | меню «Куди везти · Динаміка · Таблиця» |
| 11 | `.streamlit/config.toml` | тема | кольори застосунку |
| 12 | `tests/` | тести | `pytest` і `AppTest` |
| 13 | `requirements.txt`, `Dockerfile` | деплой | Community Cloud або Docker |

Як влаштований фінальний застосунок — від CSV до браузера:

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    CSV[("data/<br>wfp_food_prices_ukr.csv")] --> READ["bread_data.read_prices<br>16 671 рядків, 8 товарів"]
    READ --> CACHE["app_data.load_prices<br>@st.cache_data"]
    UI["streamlit_app.py<br>фільтри в sidebar"] --> STATE["st.session_state<br>commodity, oblasts, years"]
    CACHE --> SEL["app_data.current_selection<br>filter_prices, change_by_oblast"]
    STATE --> SEL
    SEL --> NAV{"st.navigation<br>яка сторінка?"}
    NAV --> P1["regions.py<br>KPI + стовпчики"]
    NAV --> P2["trend.py<br>лінії по місяцях"]
    NAV --> P3["table.py<br>таблиця + CSV"]
    P1 --> CH["charts.py<br>Plotly: сірий + акцент"]
    P2 --> CH
    CH --> BR["браузер<br>localhost:8501"]
    P3 --> BR

    class CSV,READ,SEL,P1,P2,P3,CH step
    class CACHE success
    class STATE warning
    class NAV decision
    class UI,BR step
```

Логіка (`bread_data.py`, `charts.py`) не знає про Streamlit — її перевіряє звичайний `pytest`. Streamlit-файли лише читають віджети й показують результат. Цей поділ — та сама ідея, що в довіднику, розділ [«Архітектура: інтерфейс окремо від логіки»](../reference/streamlit.md#architecture).

## Оточення { #setup }

Потрібні Python 3.12, як у всій книзі, і клон репозиторію: застосунок читає дані з папки `data/` у корені.

=== "Linux / macOS"

    ```bash
    git clone https://github.com/NikoriakViktor/data-science-visualization.git
    cd data-science-visualization/projects/streamlit_bread
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    ```

=== "Windows (PowerShell)"

    ```powershell
    git clone https://github.com/NikoriakViktor/data-science-visualization.git
    cd data-science-visualization\projects\streamlit_bread
    py -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    ```

=== "Windows (cmd)"

    ```bat
    git clone https://github.com/NikoriakViktor/data-science-visualization.git
    cd data-science-visualization\projects\streamlit_bread
    py -m venv .venv
    .venv\Scripts\activate.bat
    pip install -r requirements.txt
    ```

`requirements.txt` — три бібліотеки, більше застосунку не треба:

```text
streamlit>=1.68,<2
pandas>=2.2
plotly>=6.0
```

Перевір встановлення:

```bash
streamlit version
```

```text
Streamlit, version 1.68.0
```

Якщо оболонка каже, що команди `streamlit` немає, — віртуальне оточення не активоване. Те саме можна запустити через інтерпретатор: `python -m streamlit run ...` (у Windows — `py -m streamlit run ...` або `.venv\Scripts\python -m streamlit run ...`).

Структура проєкту, до якої ми прийдемо:

```text
streamlit_bread/
├── .streamlit/config.toml   ← тема (крок 11)
├── app_pages/               ← сторінки (крок 10)
│   ├── regions.py
│   ├── trend.py
│   └── table.py
├── tests/                   ← тести (крок 12)
├── app_data.py              ← кеш і фільтри для всіх сторінок
├── bread_data.py            ← дані: без Streamlit
├── charts.py                ← графіки Plotly
├── step_01_hello.py … step_09_state.py
├── streamlit_app.py         ← фінальний застосунок
├── requirements.txt
└── Dockerfile
```

---

## Крок 1. Перший запуск { #step-1 }

Перший файл — три рядки тексту. Мета кроку — переконатись, що оточення працює, і запам'ятати команду запуску.

```python
# step_01_hello.py — перший запуск: сторінка з трьох рядків
import streamlit as st

st.title("Хліб по областях")
st.write("Дашборд для Марти Петрівни: куди фонд «Хлібний кошик» везе хліб першим і чому.")
st.caption("Дані: WFP, ціни на регіональних ринках України.")
```

```bash
streamlit run step_01_hello.py
```

У терміналі (скорочено):

```text
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
```

Браузер відкриється сам; якщо ні — відкрий `http://localhost:8501`. Зупинити сервер — `Ctrl+C` у терміналі.

![Крок 1: заголовок «Хліб по областях», рядок про Марту Петрівну і підпис про дані](img/st_01_hello.png)

`streamlit run` піднімає вебсервер, виконує файл і перетворює кожен виклик `st.*` на елемент сторінки. Більше про запуск — у довіднику, розділ [«Перший застосунок і запуск»](../reference/streamlit.md#run).

!!! warning "Типова помилка: `python step_01_hello.py`"
    Якщо запустити файл звичайним `python`, сторінки не буде. Скрипт виконається в терміналі без сервера, і Streamlit лише попередить:

    ```text
    Warning: to view this Streamlit app on a browser, run it with the following
      command:

        streamlit run step_01_hello.py [ARGUMENTS]
    ```

    Далі йде ще кілька рядків `missing ScriptRunContext! This warning can be ignored when running in bare mode.` Виправлення — `streamlit run step_01_hello.py`.

---

## Крок 2. Модель перезапуску { #step-2 }

Це найважливіший крок. Додамо слайдер року і будемо друкувати в термінал, що відбувається при кожній дії. Дані поки читаємо функцією `read_prices()` з `bread_data.py` (її розберемо в кроці 3) — **без кешу**.

```python
# step_02_rerun.py — модель перезапуску: кожна дія виконує файл від першого рядка
import time

import streamlit as st

from bread_data import num, read_prices

started = time.perf_counter()
prices = read_prices()  # без кешу: читаємо CSV на кожному перезапуску
print(f"▶ скрипт стартував: read_prices() {time.perf_counter() - started:.2f} с, {len(prices)} рядків")

st.title("Хліб по областях")

year = st.slider("Рік", 2019, 2026, 2025)
print(f"  slider повернув {year}")

bread = prices[(prices["commodity"] == "Bread (first grade flour)") & (prices["year"] == year)]
st.write(f"Хліб першого ґатунку в {year} році: у середньому **{num(bread['price'].mean(), 2)} грн/кг**.")
```

```bash
streamlit run step_02_rerun.py
```

Відкрили сторінку і двічі зсунули слайдер на рік назад. У терміналі:

```text
▶ скрипт стартував: read_prices() 0.06 с, 16671 рядків
  slider повернув 2025
▶ скрипт стартував: read_prices() 0.06 с, 16671 рядків
  slider повернув 2024
▶ скрипт стартував: read_prices() 0.05 с, 16671 рядків
  slider повернув 2023
```

Кожна зміна віджета **виконує весь файл знову, від першого рядка до останнього**: тричі «скрипт стартував», тричі читання CSV. `st.slider` не «чекає» на користувача — він повертає поточне значення, і код нижче працює з ним, як зі звичайною змінною.

Що відбувається за одну дію користувача:

```mermaid
sequenceDiagram
    participant U as Марта Петрівна
    participant B as браузер
    participant S as сервер Streamlit
    participant P as step_02_rerun.py
    U->>B: зсуває слайдер на 2024
    B->>S: WebSocket: slider = 2024
    S->>P: виконати файл з першого рядка
    P->>P: read_prices(): CSV з диска, 0.06 с
    P->>S: st.title, st.slider → 2024, st.write
    S-->>B: нові елементи сторінки
    B-->>U: «у середньому … грн/кг» за 2024
```

З цього випливає решта сторінки: дорогі операції треба кешувати ([крок 3](#step-3)), а значення, які мають пережити перезапуск, — класти в `st.session_state` ([крок 9](#step-9)). Детально — у довіднику, розділ [«Скрипт перезапускається згори донизу»](../reference/streamlit.md#rerun).

??? question "Перевір себе"

    Скільки разів виконається `read_prices()`, якщо відкрити сторінку і п'ять разів зсунути слайдер?

??? success "Відповідь"

    Шість: один раз при відкритті і по разу на кожну зміну. 0,06 с — дрібниця, але на файлі в мільйон рядків чи на запиті до бази кожен клік чекав би секунди.

---

## Крок 3. Дані й кеш { #step-3 }

Тепер — шар даних. Усе, що стосується pandas, живе в `bread_data.py`, без жодного `st.*`. Найважливіші дві функції — пошук папки `data/` і читання цін:

```python
# bread_data.py (фрагмент)
PRICES_FILE = "wfp_food_prices_ukr.csv"

# Регіональні ринки WFP з повними роками — з 2019-го (2018 має лише грудень).
FIRST_DATE = "2019-01-01"

# ...

def find_data_dir(start: Path | None = None) -> Path:
    """Іде вгору від цього файлу, доки не знайде папку data/ з цінами WFP."""
    here = (start or Path(__file__)).resolve()
    for folder in [here, *here.parents]:
        candidate = folder / "data"
        if (candidate / PRICES_FILE).exists():
            return candidate
    raise FileNotFoundError(
        f"Не знайшов data/{PRICES_FILE} вище за {here}. "
        "Запускай застосунок із клону репозиторію книги."
    )


def read_prices(data_dir: Path | None = None) -> pd.DataFrame:
    """Читає ціни WFP і лишає регіональні ринки з 2019 року (без National Average)."""
    path = (data_dir or find_data_dir()) / PRICES_FILE
    raw = pd.read_csv(
        path,
        usecols=["date", "admin1", "market", "commodity", "unit", "price"],
        parse_dates=["date"],
    )
    prices = raw[
        raw["admin1"].notna()
        & raw["commodity"].isin(list(COMMODITY_UA))
        & (raw["date"] >= FIRST_DATE)
    ].copy()
    prices["oblast"] = prices["admin1"].map(OBLAST_UA).fillna(prices["admin1"])
    prices["year"] = prices["date"].dt.year
    return prices.drop(columns="admin1").reset_index(drop=True)
```

Тут усе знайоме з розділів 1 і 4: `usecols` і `parse_dates` у `read_csv`, фільтр без National Average (`admin1` порожній — це середнє по країні, яке WFP вело лише до 2017 року), переклад областей словником `OBLAST_UA`. `COMMODITY_UA` — вісім товарів набору з українськими підписами.

У Streamlit-файлі обгортаємо читання декоратором `st.cache_data`:

```python
# step_03_cache.py — дані читаються один раз: st.cache_data
import streamlit as st

from bread_data import read_prices


@st.cache_data(show_spinner="Читаю ціни WFP…")
def load_prices():
    print("  load_prices(): читаю CSV з диска")
    return read_prices()


print("▶ скрипт стартував")
prices = load_prices()

st.title("Хліб по областях")
st.write(f"Рядків: **{len(prices)}**, областей: **{prices['oblast'].nunique()}**, "
         f"період: {prices['date'].min():%m.%Y}–{prices['date'].max():%m.%Y}.")
st.dataframe(prices.head(10), hide_index=True)
```

Відкрили сторінку і двічі її оновили (`F5`). У терміналі:

```text
▶ скрипт стартував
  load_prices(): читаю CSV з диска
▶ скрипт стартував
▶ скрипт стартував
```

Скрипт виконався тричі, CSV прочитано один раз. Кеш спільний для всіх користувачів і вкладок браузера: друга людина, яка відкриє дашборд, теж не чекатиме читання файлу.

![Крок 3: 16 671 рядок, 24 області, період 01.2019–08.2026 і перші 10 рядків таблиці](img/st_03_cache.png)

Правило з довідника, розділ [«Кешування»](../reference/streamlit.md#cache): кешуй дороге **джерело** (читання файлу), а дешеві фільтри роби вже поза кешованою функцією. Тоді кеш має один запис, а не по запису на кожну комбінацію фільтрів.

!!! warning "Типова помилка: `FileNotFoundError` через відносний шлях"
    Найпростіший код читання — `pd.read_csv("data/wfp_food_prices_ukr.csv")`. Шлях `data/...` рахується від **поточної папки терміналу**, а не від файлу зі скриптом. Запустили з `projects/streamlit_bread/` — і на сторінці червоний блок:

    ```text
    FileNotFoundError: [Errno 2] No such file or directory: 'data/wfp_food_prices_ukr.csv'
    ```

    Виправлення — будувати шлях від `__file__`, як `find_data_dir()` вище. Тоді застосунок працює з будь-якої папки: `streamlit run streamlit_app.py` у `projects/streamlit_bread/` і `streamlit run projects/streamlit_bread/streamlit_app.py` з кореня репозиторію.

---

## Крок 4. Фільтри в бічній панелі { #step-4 }

Марта Петрівна хоче сама обрати товар, області й роки. Віджети в `with st.sidebar:` потрапляють у бічну панель; кожен повертає значення, яке далі передаємо у звичайну функцію pandas.

```python
# step_04_filters.py — фільтри в бічній панелі
import streamlit as st

from bread_data import COMMODITY_UA, filter_prices, read_prices


@st.cache_data(show_spinner="Читаю ціни WFP…")
def load_prices():
    return read_prices()


prices = load_prices()

with st.sidebar:
    st.header("Фільтри")
    commodity = st.selectbox("Товар", list(COMMODITY_UA), format_func=COMMODITY_UA.get)
    oblasts = st.multiselect("Області", sorted(prices["oblast"].unique()),
                             placeholder="усі області")
    years = st.slider("Період", 2019, 2026, (2021, 2025))

filtered = filter_prices(prices, commodity, oblasts, years)

st.title("Хліб по областях")
st.write(f"{COMMODITY_UA[commodity]}, {years[0]}–{years[1]}: **{len(filtered)}** рядків.")
st.dataframe(filtered.head(20), hide_index=True)
```

Три деталі, які варто помітити:

- `format_func=COMMODITY_UA.get` — у списку видно «Хліб із борошна першого ґатунку», а повертається ключ `"Bread (first grade flour)"`, за яким фільтруємо дані.
- Порожній `st.multiselect` означає «усі області» — так домовились у `filter_prices`. 24 області за замовчуванням зайняли б пів панелі.
- Кортеж `(2021, 2025)` як значення робить зі слайдера діапазон: він повертає два роки.

Сама фільтрація — у `bread_data.py`:

```python
# bread_data.py (фрагмент)
def filter_prices(
    prices: pd.DataFrame,
    commodity: str,
    oblasts: list[str],
    years: tuple[int, int],
) -> pd.DataFrame:
    """Рядки одного товару за роки years; порожній список областей = усі області."""
    mask = (prices["commodity"] == commodity) & prices["year"].between(*years)
    if oblasts:
        mask &= prices["oblast"].isin(oblasts)
    return prices[mask]
```

![Крок 4: фільтри в бічній панелі, 1348 рядків хліба першого ґатунку за 2021–2025](img/st_04_filters.png)

Що повертає кожен віджет і які в них пастки — у довіднику, розділ [«Віджети вводу»](../reference/streamlit.md#widgets).

---

## Крок 5. KPI: три числа на картках { #step-5 }

1348 рядків Марті Петрівні не потрібні. Їй потрібні три числа: скільки коштує, де найбільше зростання, на скількох областях це пораховано. Спершу — функції в `bread_data.py`:

```python
# bread_data.py (фрагмент)
def change_by_oblast(filtered: pd.DataFrame, years: tuple[int, int]) -> pd.DataFrame:
    """Середня ціна за перший і останній рік періоду та зміна у %, від найбільшої.

    Область, де немає даних за один із двох років, випадає з порівняння.
    """
    first, last = years
    empty = pd.DataFrame(columns=["oblast", "price_first", "price_last", "change_pct"])
    if first >= last:
        return empty  # один рік — порівнювати нема з чим
    yearly = filtered.pivot_table(
        index="oblast", columns="year", values="price", aggfunc="mean"
    )
    if first not in yearly.columns or last not in yearly.columns:
        return empty
    table = (
        yearly[[first, last]]
        .dropna()
        .set_axis(["price_first", "price_last"], axis=1)
        .assign(change_pct=lambda d: (d["price_last"] / d["price_first"] - 1) * 100)
        .sort_values("change_pct", ascending=False)
        .reset_index()
    )
    return table


# ...

def kpis(table: pd.DataFrame) -> dict:
    """Числа для рядка KPI з таблиці change_by_oblast.

    Рахуємо лише області, де є обидва роки: інакше середня «стрибне»,
    коли з вибірки зникне дорога чи дешева область, хоча ціни не змінились.
    """
    if table.empty:
        return {"price_first": None, "price_last": None, "change_pct": None,
                "leader": None, "leader_pct": None, "oblasts": 0}
    price_first = table["price_first"].mean()
    price_last = table["price_last"].mean()
    return {
        "price_first": price_first,
        "price_last": price_last,
        "change_pct": (price_last / price_first - 1) * 100,
        "leader": table["oblast"].iloc[0],
        "leader_pct": table["change_pct"].iloc[0],
        "oblasts": len(table),
    }
```

Це той самий `pivot_table`, що в завданні [«Спробуй самостійно»](../intro_pandas.md#practice) частини про pandas: середня ціна за рік у кожній області, зміна у відсотках, сортування. Тепер його результат стає картками.

Нове порівняно з кроком 4 (повний файл — `step_05_kpi.py`):

```python
# step_05_kpi.py — рядок KPI: st.metric з дельтою
# ...
filtered = filter_prices(prices, commodity, oblasts, years)
table = change_by_oblast(filtered, years)
unit = unit_of(prices, commodity)

st.title("Хліб по областях")
st.caption(f"{COMMODITY_UA[commodity]}, середня ціна за рік, {years[0]} → {years[1]}")

if table.empty:
    st.warning("Оберіть період щонайменше з двох років і області, де є ціни за обидва роки.",
               title="Нема з чим порівняти")
    st.stop()

k = kpis(table)
col1, col2, col3 = st.columns(3)
col1.metric(f"Середня ціна, {years[1]}", f"{num(k['price_last'], 2)} грн/{unit}",
            f"{num(k['change_pct'], sign=True)}% до {years[0]}", delta_color="inverse",
            border=True)
col2.metric("Найбільше зростання", k["leader"], f"{num(k['leader_pct'], sign=True)}%",
            delta_color="inverse", border=True)
col3.metric("Областей у порівнянні", k["oblasts"],
            help="Лише області, де є ціни і за перший, і за останній рік періоду.",
            border=True)
```

![Крок 5: KPI — 45,08 грн/кг (+93,6 % до 2021), найбільше зростання — Херсонська (+149,7 %), 21 область у порівнянні](img/st_05_kpi.png)

- **`delta_color="inverse"`.** За замовчуванням `st.metric` фарбує зростання зеленим — «добре». Для ціни хліба зростання — погана новина, тому кольори перевертаємо: стрілка вгору стає червоною.
- **Дельта — рядок** `"+93,6% до 2021"`. Стрілку й колір Streamlit визначає за першим символом: `-` — вниз, інше — вгору. Функція `num(..., sign=True)` ставить знак і кому замість крапки.
- **`st.stop()`** зупиняє скрипт: якщо порівнювати нема з чим (період з одного року), користувач бачить пояснення замість `KeyError` або порожніх карток.
- **Середнє — лише по 21 області з обома роками.** Якби ми рахували середню за 2021 по 24 областях, а за 2025 — по 21, зміна залежала б від того, які області зникли з даних, а не від цін.

---

## Крок 6. Графіки Plotly { #step-6 }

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

## Крок 7. Таблиця і завантаження CSV { #step-7 }

Марта Петрівна пересилає цифри донорам, тому під графіками — таблиця, яку можна скачати. `column_config` задає людські назви стовпців, формат чисел і смужку прогресу замість голого відсотка.

Нове порівняно з кроком 6:

```python
# step_07_table.py — таблиця з column_config і завантаження CSV
# ...
st.subheader("Таблиця для звіту")
st.dataframe(
    table,
    hide_index=True,
    column_config={
        "oblast": st.column_config.TextColumn("Область"),
        "price_first": st.column_config.NumberColumn(f"{years[0]}, грн/{unit}", format="%.2f"),
        "price_last": st.column_config.NumberColumn(f"{years[1]}, грн/{unit}", format="%.2f"),
        "change_pct": st.column_config.ProgressColumn(
            "Зміна, %", format="%.1f%%", min_value=0.0,
            max_value=float(max(table["change_pct"].max(), 1.0)),
        ),
    },
    alt="Зміна ціни за областями",
)
st.download_button(
    "Завантажити CSV",
    data=table.round(2).to_csv(index=False).encode("utf-8-sig"),
    file_name=csv_name(commodity, years),
    mime="text/csv",
    icon=":material/download:",
)
```

![Крок 7: таблиця з назвами стовпців «Область», «2021, грн/кг», «2025, грн/кг», смужками зміни і кнопкою «Завантажити CSV»](img/st_07_table.png)

- `column_config` змінює лише **показ**: у DataFrame стовпці так і лишаються `price_first`, `change_pct`, і в CSV потрапляють саме ці імена.
- `encode("utf-8-sig")` додає на початок файлу мітку BOM. За нею Excel розпізнає кодування UTF-8 і показує кирилицю в назвах областей.
- `csv_name("Bread (first grade flour)", (2021, 2025))` дає `bread_first_grade_flour_2021_2025.csv` — ім'я без пробілів і дужок.

Таблиці, редагування і вибір рядків — у довіднику, розділ [«Дані й графіки»](../reference/streamlit.md#data); інші способи віддати файл — розділ [«Файли»](../reference/streamlit.md#files).

---

## Крок 8. Макет: вкладки й колонки { #step-8 }

Сторінка стала довгою: KPI, два графіки, таблиця. Марта Петрівна має бачити головне без прокрутки. Ліна лишає KPI вгорі, а решту розкладає по вкладках: першою — «Області», бо це відповідь на «куди везти».

Нове порівняно з кроком 7:

```python
# step_08_layout.py — макет: KPI зверху, решта по вкладках
import streamlit as st

# ...
st.set_page_config(page_title="Хліб по областях", page_icon=":material/bakery_dining:",
                   layout="wide")

# ...
tab_regions, tab_trend, tab_table = st.tabs(["Області", "Динаміка", "Таблиця"])

with tab_regions:
    bars = change_chart(table, years)
    st.plotly_chart(bars, alt=bars.layout.title.text)
    if missing := missing_oblasts(filtered, table):
        st.caption("Без даних за обидва роки, тому не в порівнянні: " + ", ".join(missing) + ".")

with tab_trend:
    trend = trend_chart(monthly_by_oblast(filtered), monthly_mean(filtered), unit)
    st.plotly_chart(trend, alt=trend.layout.title.text)

with tab_table:
    left, right = st.columns([3, 1])
    with left:
        st.dataframe(
            # ... той самий column_config, що в кроці 7
        )
    with right:
        st.download_button(
            "Завантажити CSV",
            data=table.round(2).to_csv(index=False).encode("utf-8-sig"),
            file_name=csv_name(commodity, years),
            mime="text/csv",
            icon=":material/download:",
            width="stretch",
        )
        st.caption("Файл відкривається в Excel з кирилицею: кодування UTF-8 з BOM.")
```

![Крок 8: широка сторінка, KPI в рядок і вкладки «Області · Динаміка · Таблиця»](img/st_08_tabs.png)

- `st.set_page_config(layout="wide")` — сторінка на всю ширину вікна, назва й іконка вкладки браузера. Іконки `:material/...:` — це Material Symbols.
- `st.columns([3, 1])` — дві колонки з пропорцією ширин 3 : 1.
- `width="stretch"` розтягує кнопку на всю ширину колонки (кнопки за замовчуванням вузькі, за розміром тексту).

!!! tip "Вкладки не економлять обчислень"
    `st.tabs` лише ховає вміст: при кожному перезапуску Python виконує код **усіх** вкладок, і браузер отримує всі три графіки. Тут це дешево. Якщо у вкладці щось важке (запит до бази, модель), винеси його на окрему сторінку ([крок 10](#step-10)) або вмикай перемикачем `st.segmented_control` з `if`.

Усі контейнери (`st.sidebar`, `st.columns`, `st.tabs`, `st.expander`, `st.container`) — у довіднику, розділ [«Макет»](../reference/streamlit.md#layout).

---

## Крок 9. Стан: кнопка «Скинути фільтри» { #step-9 }

Марта Петрівна наклацала області, змінила роки — і хоче повернутись до стандартного вигляду. Кнопка «Скинути фільтри» має змінити значення **інших** віджетів. Для цього віджети отримують `key`, і їхні значення живуть у `st.session_state` — словнику, який переживає перезапуски.

Нове порівняно з кроком 8:

```python
# step_09_state.py — стан: значення фільтрів у st.session_state і кнопка «Скинути»
# ...
DEFAULTS = {"commodity": "Bread (first grade flour)", "oblasts": [], "years": (2021, 2025)}
for name, value in DEFAULTS.items():
    st.session_state.setdefault(name, value)


def reset_filters():
    """Колбек кнопки: виконується ДО перезапуску, тож віджети ще не створені."""
    for name, value in DEFAULTS.items():
        st.session_state[name] = value


prices = load_prices()

with st.sidebar:
    st.header("Фільтри")
    commodity = st.selectbox("Товар", list(COMMODITY_UA), format_func=COMMODITY_UA.get,
                             key="commodity")
    oblasts = st.multiselect("Області", sorted(prices["oblast"].unique()),
                             placeholder="усі області", key="oblasts")
    years = st.slider("Період", 2019, 2026, key="years")
    st.button("Скинути фільтри", icon=":material/restart_alt:", on_click=reset_filters,
              width="stretch")
```

![Крок 9: під фільтрами з'явилась кнопка «Скинути фільтри»](img/st_09_state.png)

Порядок подій після кліку:

1. Streamlit викликає колбек `reset_filters` — **до** перезапуску скрипту.
2. Колбек записує значення за замовчуванням у `st.session_state["commodity"]`, `["oblasts"]`, `["years"]`.
3. Скрипт виконується з першого рядка, і віджети з цими `key` показують нові значення.

Значення за замовчуванням тепер живуть в одному місці — `DEFAULTS`. У самих віджетах їх більше немає (`st.slider("Період", 2019, 2026, key="years")` — без `(2021, 2025)`).

!!! warning "Типова помилка: змінити стан після створення віджета"
    Інтуїтивний код — перевірити кнопку через `if` і там очистити фільтр:

    ```python
    oblasts = st.multiselect("Області", ["Львівська", "Херсонська"], key="oblasts")
    if st.button("Скинути фільтри"):
        st.session_state["oblasts"] = []
    ```

    Після кліку на сторінці помилка:

    ```text
    streamlit.errors.StreamlitWidgetAlreadyInstantiatedError: `st.session_state['oblasts']` cannot be modified after the widget with that key is instantiated. Assign `st.session_state['oblasts']` before creating the widget, or update it from an `on_change` or `on_click` callback, which runs before the widget is instantiated. ...
    ```

    У момент, коли виконується `if st.button(...)`, мультиселект у цьому запуску вже створено. Виправлення — те, що підказує сам текст помилки: колбек `on_click`, як у `step_09_state.py`.

!!! warning "Типова помилка: значення і в `session_state`, і в аргументі віджета"
    Якщо залишити `st.slider("Період", 2019, 2026, (2019, 2026), key="years")` і водночас записати `years` у `st.session_state`, Streamlit візьме значення зі стану і попередить:

    ```text
    The widget with key "years" was created with a default value but also had its value set via the Session State API.
    ```

    Значення за замовчуванням має бути в одному місці. Ми тримаємо їх у `DEFAULTS`.

Колбеки, `key` і стан між перезапусками — у довіднику, розділи [«Стан»](../reference/streamlit.md#state) і [«Колбеки»](../reference/streamlit.md#callbacks).

---

## Крок 10. Кілька сторінок { #step-10 }

Вкладки в одному файлі вже тісні: `step_09_state.py` розрісся до 104 рядків. Фінальний застосунок розкладаємо на сторінки: `streamlit_app.py` — вхідна точка з фільтрами й меню, кожна сторінка — окремий файл в `app_pages/`. Спільне (кеш, фільтри, поточний вибір) — в модулі `app_data.py`, бо сторінки виконуються у власному просторі імен і не бачать функцій зі `streamlit_app.py`.

```python
# app_data.py
"""Спільне для всіх сторінок: кешовані дані, фільтри за замовчуванням, поточний вибір.

Сторінки з app_pages/ виконуються у власному просторі імен і не бачать функцій
зі streamlit_app.py, тому все спільне живе тут.
"""

import streamlit as st

from bread_data import change_by_oblast, filter_prices, read_prices, unit_of

DEFAULTS = {"commodity": "Bread (first grade flour)", "oblasts": [], "years": (2021, 2025)}


@st.cache_data(show_spinner="Читаю ціни WFP…")
def load_prices():
    return read_prices()


def init_filters():
    """Записує значення за замовчуванням у session_state один раз за сесію."""
    for name, value in DEFAULTS.items():
        st.session_state.setdefault(name, value)


def reset_filters():
    """Колбек кнопки: виконується ДО перезапуску, тож віджети ще не створені."""
    for name, value in DEFAULTS.items():
        st.session_state[name] = value


def current_selection() -> dict:
    """Дані під поточні фільтри з session_state; зупиняє сторінку, якщо порівнювати нема з чим."""
    prices = load_prices()
    commodity = st.session_state["commodity"]
    years = st.session_state["years"]
    filtered = filter_prices(prices, commodity, st.session_state["oblasts"], years)
    table = change_by_oblast(filtered, years)
    if table.empty:
        st.warning("Оберіть період щонайменше з двох років і області, де є ціни за обидва роки.",
                   title="Нема з чим порівняти")
        st.stop()
    return {"commodity": commodity, "years": years, "filtered": filtered, "table": table,
            "unit": unit_of(prices, commodity)}
```

Вхідна точка — фільтри в бічній панелі (вони однакові на всіх сторінках) і меню вгорі:

```python
# streamlit_app.py — фінальний застосунок: фільтри для всіх сторінок + навігація
import streamlit as st

from app_data import init_filters, load_prices, reset_filters
from bread_data import COMMODITY_UA

st.set_page_config(page_title="Хліб по областях", page_icon=":material/bakery_dining:",
                   layout="wide")

init_filters()
prices = load_prices()

with st.sidebar:
    st.header("Фільтри")
    st.selectbox("Товар", list(COMMODITY_UA), format_func=COMMODITY_UA.get, key="commodity")
    st.multiselect("Області", sorted(prices["oblast"].unique()), placeholder="усі області",
                   key="oblasts")
    st.slider("Період", 2019, 2026, key="years")
    st.button("Скинути фільтри", icon=":material/restart_alt:", on_click=reset_filters,
              width="stretch")
    st.caption("Дані: WFP, регіональні ринки, 01.2019–08.2026. Рік 2026 — неповний.")

page = st.navigation(
    [
        st.Page("app_pages/regions.py", title="Куди везти", icon=":material/location_on:",
                help="Зміна ціни за областями за період: де товар подорожчав найбільше."),
        st.Page("app_pages/trend.py", title="Динаміка", icon=":material/show_chart:",
                help="Ціна по місяцях: сірі лінії — області, помаранчева — середня."),
        st.Page("app_pages/table.py", title="Таблиця", icon=":material/table_view:",
                help="Ціни за перший і останній рік періоду, зміна у % і CSV для звіту."),
    ],
    position="top",
)

st.title("Хліб по областях")
st.caption(f"{COMMODITY_UA[st.session_state['commodity']]}, "
           f"{st.session_state['years'][0]} → {st.session_state['years'][1]}")
page.run()
```

Сторінка — звичайний скрипт без функцій-обгорток. Наприклад, динаміка:

```python
# app_pages/trend.py — динаміка ціни по місяцях
import streamlit as st

from app_data import current_selection
from bread_data import monthly_by_oblast, monthly_mean
from charts import trend_chart

sel = current_selection()
trend = trend_chart(monthly_by_oblast(sel["filtered"]), monthly_mean(sel["filtered"]),
                    sel["unit"])
st.plotly_chart(trend, alt=trend.layout.title.text)
st.caption("Наведи на сіру лінію, щоб побачити область. Подвійний клік — повернути масштаб.")
```

`app_pages/regions.py` — KPI і стовпчики з кроків 5–6, `app_pages/table.py` — таблиця й кнопка з кроку 7; повні файли — у [репозиторії](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/streamlit_bread/app_pages).

```bash
streamlit run streamlit_app.py
```

![Сторінка «Динаміка»: меню вгорі, сірі лінії областей і помаранчева середня, заголовок «Середня ціна зросла з 22 до 48 грн/кг (×2,2)»](img/st_app_trend.png)

![Сторінка «Таблиця»: ціни 2021 і 2025 за областями, смужки зміни і кнопка CSV](img/st_app_table.png)

- `st.navigation([...], position="top")` повертає обрану сторінку, `page.run()` виконує її файл. Код до `page.run()` (фільтри, заголовок) виконується на **кожній** сторінці.
- Фільтри зберігаються при переході між сторінками, бо віджети створює вхідна точка на кожному запуску, і їхні `key` живуть у `st.session_state`.
- Адреси сторінок беруться з імен файлів: `/trend`, `/table`; перша сторінка — `/`.
- Папка називається `app_pages/`, а не `pages/`: папку `pages/` Streamlit сканує сам (старий спосіб багатосторінкових застосунків), і два способи навігації конфліктували б.

Інший приклад багатосторінкового застосунку і `st.query_params` — у довіднику, розділ [«Кілька сторінок»](../reference/streamlit.md#pages).

---

## Крок 11. Тема й `.streamlit/config.toml` { #step-11 }

Кольори застосунку задає файл `.streamlit/config.toml` поруч зі `streamlit_app.py`. Він уже лежить у папці проєкту, тому тему ти бачив на всіх скриншотах — помаранчеві слайдер і вкладки:

```toml
# Тема застосунку. Streamlit читає цей файл з .streamlit/ поруч зі streamlit_app.py.
[theme]
base = "light"
primaryColor = "#b5541c"          # темніший відтінок помаранчевого: білий текст на кнопці читається
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f5f5f5"
textColor = "#1a1a1a"
```

- **Де Streamlit шукає файл.** Streamlit 1.68 читає `.streamlit/config.toml` з домашньої папки, з поточної папки терміналу і з папки головного скрипта; пізніший перекриває раніший. Ми перевірили запуском з кореня репозиторію (`streamlit run projects/streamlit_bread/streamlit_app.py`): тема застосувалась.
- **Контраст.** Акцент графіків `#e07b39` з розділу Matplotlib на білому має контраст 2,97 : 1 — для білого тексту на кнопці цього замало. Для теми взято `#b5541c` (4,94 : 1), для графіків — `#d46b2b` (3,54 : 1, достатньо для стовпчиків і ліній).
- Сервер перезапускати не треба: Streamlit стежить за `config.toml`. Ми змінили `primaryColor` при запущеному сервері — після оновлення сторінки в браузері (`F5`) слайдер перефарбувався.

`set_page_config`, секрети в `.streamlit/secrets.toml` і решта налаштувань — у довіднику, розділ [«Налаштування й секрети»](../reference/streamlit.md#config).

---

## Крок 12. Тести { #step-12 }

Два види тестів — за двома шарами застосунку:

- **логіка** (`bread_data.py`) — звичайний `pytest`, без Streamlit;
- **інтерфейс** — `streamlit.testing.v1.AppTest`: виконує скрипт без браузера й сервера, дає «натиснути» віджети і перевірити, що з'явилось.

```python
# tests/test_bread_data.py (фрагмент)
def test_change_drops_oblasts_without_both_years(prices):
    filtered = filter_prices(prices, BREAD, [], (2021, 2025))
    table = change_by_oblast(filtered, (2021, 2025))
    assert len(table) == 21
    assert missing_oblasts(filtered, table) == ["Донецька", "Луганська", "Одеська"]
    assert table["change_pct"].is_monotonic_decreasing


def test_bread_leader_2021_2025(prices):
    table = change_by_oblast(filter_prices(prices, BREAD, [], (2021, 2025)), (2021, 2025))
    k = kpis(table)
    assert k["leader"] == "Херсонська"
    assert round(k["leader_pct"], 1) == 149.7
```

```python
# tests/test_app.py (фрагмент)
APP_DIR = Path(__file__).resolve().parents[1]
APP = str(APP_DIR / "streamlit_app.py")
STEPS = sorted(APP_DIR.glob("step_*.py"))


def run_app() -> AppTest:
    return AppTest.from_file(APP, default_timeout=30).run()


@pytest.mark.parametrize("step", STEPS, ids=[s.name for s in STEPS])
def test_every_step_runs(step):
    at = AppTest.from_file(str(step), default_timeout=30).run()
    assert not at.exception

# ...

def test_reset_button_restores_defaults():
    at = run_app()
    at.multiselect(key="oblasts").select("Львівська").run()
    at.slider(key="years").set_range(2019, 2026).run()
    assert at.session_state["oblasts"] == ["Львівська"]
    at.button[0].click().run()
    assert at.session_state["oblasts"] == []
    assert tuple(at.session_state["years"]) == (2021, 2025)
    assert not at.exception


@pytest.mark.parametrize("page", ["app_pages/trend.py", "app_pages/table.py"])
def test_other_pages_open(page):
    at = run_app()
    at.switch_page(page).run()
    assert not at.exception
```

- `at.multiselect(key="oblasts")` знаходить віджет за `key` — ще одна причина давати віджетам ключі.
- `.run()` після кожної дії — як перезапуск у браузері.
- `test_every_step_runs` запускає **кожен** файл кроку: якщо зміна в `bread_data.py` зламає крок 4, тест це покаже.
- `default_timeout=30`: за замовчуванням `AppTest` чекає 3 секунди, а перший імпорт Plotly на повільній машині буває довшим.

```bash
pip install pytest
pytest
```

```text
.......................                                                  [100%]
23 passed in 2.79s
```

`pytest.ini` у папці проєкту додає її в `sys.path` (`pythonpath = .`), тому тести імпортують `bread_data` без встановлення пакета. Більше про `AppTest` — у довіднику, розділ [«Тести»](../reference/streamlit.md#testing).

---

## Крок 13. Деплой { #step-13 }

### Streamlit Community Cloud

Безкоштовний хостинг від розробників Streamlit. Він бере код просто з GitHub-репозиторію, тож Марта Петрівна отримає посилання, а Ліна оновлюватиме дашборд звичайним `git push`.

1. Зроби **fork** репозиторію книги у свій GitHub-акаунт (або поклади свій проєкт у власний репозиторій разом із папкою `data/`).
2. Зайди на [share.streamlit.io](https://share.streamlit.io) і увійди через GitHub.
3. **Create app** → розгорнути застосунок з GitHub-репозиторію (покроково з картинками — у [документації Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)).
4. Заповни форму:
    - **Repository** — `<твій-акаунт>/data-science-visualization`;
    - **Branch** — `main`;
    - **Entrypoint file path** (шлях до головного файлу) — `projects/streamlit_bread/streamlit_app.py`;
    - **App URL** — коротка адреса, наприклад `bread-by-oblast`.
5. **Advanced settings** → **Python version** — `3.12`, як у книзі. Секретів застосунок не потребує.
6. **Deploy**. Перший запуск встановлює залежності з `requirements.txt`, тож перші хвилини замість дашборда буде екран збірки з логом.

Що хостинг бере з репозиторію:

| Файл | Навіщо |
|---|---|
| `projects/streamlit_bread/streamlit_app.py`, `app_pages/`, `app_data.py`, `bread_data.py`, `charts.py` | сам застосунок |
| `projects/streamlit_bread/requirements.txt` | залежності: Community Cloud шукає файл залежностей у папці головного файлу, потім у корені репозиторію ([документація](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)) |
| `projects/streamlit_bread/.streamlit/config.toml` | тема |
| `data/wfp_food_prices_ukr.csv` | дані; `find_data_dir()` знайде їх, бо хостинг клонує весь репозиторій |

Файли `step_*.py`, `tests/` і `Dockerfile` хостинг не використовує — вони не заважають.

!!! warning "Що перевірити перед деплоєм"
    - Шляхи до даних будуються від `__file__`, а не від поточної папки ([крок 3](#step-3)): на сервері робоча папка інша, ніж у тебе.
    - У `requirements.txt` є все, що імпортує застосунок. Чого немає у файлі — того немає на сервері, навіть якщо локально воно встановлене.
    - Секрети (паролі, ключі API) — лише в **Advanced settings → Secrets**, ніколи в репозиторії.

### Docker

Якщо дашборд має жити на власному сервері, збираємо образ. Контекст збірки — **корінь репозиторію**, бо дані лежать у `data/`, вище за папку проєкту:

```dockerfile
# Збирати з кореня репозиторію (там лежить data/):
#   docker build -f projects/streamlit_bread/Dockerfile -t bread-dashboard .
#   docker run --rm -p 8501:8501 bread-dashboard
FROM python:3.12-slim

WORKDIR /app

COPY projects/streamlit_bread/requirements.txt projects/streamlit_bread/requirements.txt
RUN pip install --no-cache-dir -r projects/streamlit_bread/requirements.txt

COPY data/wfp_food_prices_ukr.csv data/wfp_food_prices_ukr.csv
COPY projects/streamlit_bread projects/streamlit_bread

EXPOSE 8501
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"
CMD ["streamlit", "run", "projects/streamlit_bread/streamlit_app.py", \
     "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
```

Поруч лежить `Dockerfile.dockerignore`: BuildKit читає його замість `.dockerignore` у корені і не відправляє в збірку решту репозиторію (52 МБ даних, ноутбуки, сайт книги):

```text
# Контекст збірки — корінь репозиторію; в образ потрібні лише ці файли.
*
!data/wfp_food_prices_ukr.csv
!projects/streamlit_bread/
projects/streamlit_bread/tests/
**/__pycache__/
```

```bash
cd data-science-visualization        # корінь репозиторію
docker build -f projects/streamlit_bread/Dockerfile -t bread-dashboard .
docker run --rm -p 8501:8501 bread-dashboard
```

Ми зібрали образ і запустили контейнер: `/_stcore/health` відповів `ok`, сторінка «Куди везти» відкрилась з тими самими числами. `--server.address=0.0.0.0` обов'язковий: без нього сервер слухає лише всередині контейнера.

Ще про деплой — у довіднику, розділ [«Деплой»](../reference/streamlit.md#deploy).

---

## Швидкість { #performance }

Дашборд на 16 671 рядку працює миттєво, але звички варто ставити одразу:

- **Кешуй джерело, фільтруй поза кешем.** `load_prices()` має один запис у кеші; `filter_prices` і `change_by_oblast` на кожен клік працюють з DataFrame у пам'яті.
- **Читай лише потрібне.** `usecols` у `read_csv` бере 6 стовпців з 16, а фільтр одразу відкидає зайві товари й роки: з 112 259 рядків файлу в пам'яті лишаються 16 671.
- **Кешована функція повертає копію.** `st.cache_data` віддає кожному виклику копію DataFrame, тож зміни в одному перезапуску не зіпсують кеш для інших користувачів.
- **Якщо дані оновлюються** (Тарас щотижня докладає новий CSV), додай `ttl`: `@st.cache_data(ttl="1d")` — кеш застаріє через добу.
- **Коли стане повільно:** форма `st.form` збирає кілька фільтрів в одну відправку, `@st.fragment` перезапускає лише частину сторінки. Обидва — у довіднику, розділи [«Форми»](../reference/streamlit.md#forms) і [«Фрагменти»](../reference/streamlit.md#fragment).

## Помилки та проблеми { #troubleshooting }

| Проблема | Причина | Що зробити |
|---|---|---|
| `python app.py` друкує `Warning: to view this Streamlit app on a browser, run it with...` | файл виконано без сервера Streamlit | `streamlit run app.py` |
| `streamlit: command not found` / команду не розпізнано | віртуальне оточення не активоване | активуй `.venv` або запускай `python -m streamlit run ...` |
| `FileNotFoundError: ... 'data/wfp_food_prices_ukr.csv'` | відносний шлях рахується від поточної папки терміналу | шлях від `__file__`, як `find_data_dir()` |
| кожен клік повільний, у терміналі щоразу читання CSV | читання даних без кешу | `@st.cache_data` на функції читання |
| `StreamlitWidgetAlreadyInstantiatedError` після кнопки «Скинути» | `st.session_state[key]` змінено після створення віджета | колбек `on_click` або `on_change` |
| `The widget with key "years" was created with a default value but also had its value set via the Session State API.` | значення за замовчуванням і в аргументі віджета, і в `session_state` | тримай значення в одному місці (`DEFAULTS`) |
| KPI «стрибає», хоча ціни не змінились | середня рахується по різних наборах областей у різних роках | порівнюй лише області з обома роками (`dropna()` у `change_by_oblast`) |
| на сторінці замість KPI — «Нема з чим порівняти» | період з одного року або області без цін за обидва роки | розсунь слайдер «Період» або зміни області |
| фільтри скидаються при переході на іншу сторінку | віджети створені на сторінці, а не у вхідній точці | віджети з `key` — у `streamlit_app.py` до `page.run()` |
| тема з `config.toml` не застосувалась | файл лежить не в `.streamlit/` поруч зі скриптом чи в поточній папці, або сторінку не оновлено | перевір шлях `.streamlit/config.toml`, онови сторінку (`F5`) |
| у контейнері сторінка не відкривається | сервер слухає лише `localhost` контейнера | `--server.address=0.0.0.0` і `-p 8501:8501` |
| на Community Cloud `ModuleNotFoundError` | бібліотеки немає в `requirements.txt` | додай її у файл і зроби `git push` |

## Що далі { #next }

Той самий екран на Dash — з layout і callbacks замість перезапуску скрипту — розібрано в довіднику [«Архітектура Dash»](../reference/dash_architecture.md) і в розділі [«Dash-застосунок»](../intro_pandas.md#architecture); якщо Ліна захоче поділитися фільтрами посиланням, наступний крок — `bind="query-params"` у віджетах, а якщо Тарас почне докладати дані щотижня — `ttl` у кеші й DuckDB з [розділу 5](../05_duckdb_data_lake.ipynb) замість CSV.
