# Streamlit Python: дашборд з нуля за 13 кроків

**Коротко.** Дашборд на Streamlit – це звичайний файл Python: `st.title`, `st.selectbox` і `st.plotly_chart` згори донизу, запуск командою `streamlit run`. Після кожної дії користувача скрипт виконується знову, тому читання даних закривають `st.cache_data`. Тут 13 кроків від порожньої папки до сайту в інтернеті.

О 6:14 Анна прокинулася від короткої вібрації телефона. Два дні від Максима з фронту нічого не приходило.

> **Максим**  
> Я тут. Усе добре.

Анна сіла на ліжку. Тільки тоді помітила, що тримає телефон обома руками.

> **Максим**  
> Ань, запиши мені якось, як ви там працюєте. Хвилинку.

> **Анна**  
> Екран?

> **Максим**  
> Та ні. Вас.

Уранці Соломія принесла роздрукований [ескіз дашборду](index.md). У кутку рукою Марти Петрівни було дописано «А олія?».

— Я їй зараз зроблю такий самий графік для олії.

— А потім вона попросить борошно, — сказала Анна.

Соломія вже взялася за мишку. Тепер відпустила її.

— Давайте я зроблю так, щоб вона сама вибирала.

В ескізі ми зіставляли два місяці у трьох містах. Тут Марта зможе вибирати товар, області й роки. Для початку візьмемо **Streamlit**. Соломія писатиме звичайний файл Python, а результат бачитиме у браузері.

У цих уроках ми з порожньої папки збираємо дашборд «Хліб по областях» на даних книги (`data/wfp_food_prices_ukr.csv`) і доводимо його до деплою. Для перших дев’яти кроків є окремі файли у репозиторії [`streamlit-bread-dashboard`](https://github.com/NikoriakViktor/streamlit-bread-dashboard): запусти його, подивись, що змінилось, і лише тоді читай пояснення.

Ось що вийде наприкінці:

![Фінальний застосунок: фільтри зліва, три KPI і стовпчики зміни ціни хліба за областями, Херсонська +149,7%](img/st_app_regions.png)

Відповідь, яку дашборд дає Марті Петрівні з налаштуваннями за замовчуванням (хліб із борошна першого ґатунку, 2021 → 2025): **хліб подорожчав у середньому на 93,6 %, найшвидше — у Херсонській (+149,7 %), Хмельницькій (+148,1 %) і Львівській (+133,7 %) областях**. Донецька, Луганська й Одеська випадають з порівняння: за 2025 рік у WFP немає їхніх цін.

Теорію не повторюємо — для неї є довідники: [Streamlit: усі функції](../reference/streamlit.md) і [Streamlit від нуля](../reference/streamlit_zero_to_hero.md) на іншому датасеті. Тут — практика на даних книги.

## Уроки розділу

- [1. Streamlit з нуля за 13 уроків. Перший запуск](#step-1)
- <span id="step-2"></span>[2. Чому Streamlit перезапускає скрипт](streamlit_02_rerun.md)
- <span id="step-3"></span>[3. Як працює st.cache_data у Streamlit](streamlit_03_cache.md)
- <span id="step-4"></span>[4. Фільтри Streamlit у бічній панелі](streamlit_04_filters.md)
- <span id="step-5"></span><span id="one-minute"></span>[5. Картки KPI та зміна ціни зі st.metric](streamlit_05_kpi.md)
- <span id="step-6"></span>[6. Графіки Plotly у Streamlit](streamlit_06_charts.md)
- <span id="step-7"></span>[7. Таблиця Streamlit і завантаження CSV](streamlit_07_csv.md)
- <span id="step-8"></span>[8. Макет Streamlit із вкладками й колонками](streamlit_08_layout.md)
- <span id="step-9"></span>[9. Скидання фільтрів через st.session_state](streamlit_09_state.md)
- <span id="step-10"></span>[10. Кілька сторінок у Streamlit](streamlit_10_pages.md)
- <span id="step-11"></span>[11. Тема Streamlit у config.toml](streamlit_11_theme.md)
- <span id="step-12"></span>[12. Тестування Streamlit із pytest і AppTest](streamlit_12_tests.md)
- <span id="step-13"></span><span id="performance"></span><span id="troubleshooting"></span><span id="next"></span><span id="check"></span><span id="practice"></span><span id="socratic-dialogue"></span><span id="docs"></span>[13. Публікація Streamlit у Community Cloud і Docker](streamlit_13_deploy.md)

## Які інструменти і чому саме вони { #tools }

| Інструмент | Що робить у дашборді | Чому Анна взяла його | Коли взяти інше |
|---|---|---|---|
| **pandas** | читає ціни WFP, фільтрує, рахує середні й зміну у % | уже знайомий з розділів 1–4, і саме в ньому пораховано відповіді | файл не влазить у пам'ять — DuckDB з [розділу 5](../05_duckdb_data_lake.ipynb) |
| **Streamlit** | робить зі скрипту сторінку з фільтрами | інтерфейс на Python, без HTML; перший екран — за кілька рядків | багато залежних фільтрів — [Dash](dash.md) |
| **Plotly** | малює лінії та стовпчики | Марта Петрівна наводить курсор і бачить область та ціну | графік для друку — Matplotlib |
| **`st.cache_data`** | читає CSV один раз | без нього файл на 112 259 рядків читається на кожен клік | з'єднання з базою — `st.cache_resource` |
| **`st.session_state`** | тримає фільтри між кліками й сторінками | звичайні змінні зникають після перезапуску | дані на роки — база |
| **pytest і `AppTest`** | перевіряють розрахунки й сторінки | помилка у відсотках відправить вантажівку не туди | — |
| **Community Cloud** або **Docker** | дають посилання | хмара — без власного сервера; Docker — коли сервер є | — |

Код розкладено за тим самим принципом: `bread_data.py` рахує і нічого не знає про екран, `charts.py` малює, а файли Streamlit лише з'єднують їх. Тому розрахунок можна перевірити без браузера, а графік — змінити, не чіпаючи чисел.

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

— Я створила порожню папку. Тепер у ній ще одну з назвою проєкту?

— Відкрий термінал у порожній папці. Після першої команди подивись, що там з’явиться.

`git clone` завантажить проєкт у нову папку `streamlit-bread-dashboard`. Команда `cd` переведе термінал у неї. Там лежить `requirements.txt` зі списком бібліотек. Якщо ти вже завантажив проєкт і відкрив термінал поруч із цим файлом, починай зі створення `.venv`.

Потрібні Python 3.12, як у всій книзі, і клон репозиторію дашборда. Він самодостатній: код, дані в папці `data/`, тести й `Dockerfile` лежать разом, тож усю книгу завантажувати не треба.

=== "Linux / macOS"

    ```bash
    git clone https://github.com/NikoriakViktor/streamlit-bread-dashboard.git
    cd streamlit-bread-dashboard
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    ```

=== "Windows (PowerShell)"

    ```powershell
    git clone https://github.com/NikoriakViktor/streamlit-bread-dashboard.git
    cd streamlit-bread-dashboard
    py -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    ```

=== "Windows (cmd)"

    ```bat
    git clone https://github.com/NikoriakViktor/streamlit-bread-dashboard.git
    cd streamlit-bread-dashboard
    py -m venv .venv
    .venv\Scripts\activate.bat
    pip install -r requirements.txt
    ```

`requirements.txt` — три бібліотеки, більше застосунку не треба. Версії точні (`==`), щоб на сервері стояло те саме, що перевірили тести:

```text
streamlit==1.69.0
plotly==7.3.0
pandas==3.1.2
```

Перевір встановлення:

```bash
streamlit version
```

```text
Streamlit, version 1.69.0
```

Якщо оболонка каже, що команди `streamlit` немає, — віртуальне оточення не активоване. Те саме можна запустити через інтерпретатор: `python -m streamlit run ...` (у Windows — `py -m streamlit run ...` або `.venv\Scripts\python -m streamlit run ...`).

Структура проєкту, до якої ми прийдемо:

```text
streamlit-bread-dashboard/
├── .streamlit/config.toml   ← тема (крок 11)
├── app_pages/               ← сторінки (крок 10)
│   ├── regions.py
│   ├── trend.py
│   └── table.py
├── data/                    ← ціни WFP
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

— У мене відкрилося! А де хліб?

— А який рядок твого файлу мав прочитати ціни?

Соломія перечитала файл. Заголовок і два рядки тексту. Усі три на місці. Для першого запуску цього досить.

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

---

**Перевір самостійно.** Запусти дашборд «Хліб по областях». Зміни заголовок і перевір, який рядок Python відповідає за напис у браузері.

[2. Чому Streamlit перезапускає скрипт](streamlit_02_rerun.md) →
