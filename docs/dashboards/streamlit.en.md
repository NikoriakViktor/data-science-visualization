# Streamlit Dashboard Tutorial: a Python App in 13 Steps

**In short.** A Streamlit dashboard is an ordinary Python file: `st.title`, `st.selectbox` and `st.plotly_chart` from top to bottom, started with `streamlit run`. After every action of the user the script runs again, so reading the data is wrapped in `st.cache_data`. Here are 13 steps from an empty folder to a site on the internet.

At 6:14 a.m. a brief buzz from her phone woke Anna. It had been two days since she’d heard from Maksym at the front.

> **Maksym**  
> I’m here. I’m okay.

Anna sat up in bed. Only then did she notice she was holding the phone in both hands.

> **Maksym**  
> Anna, could you record a bit of you all at work sometime? Just a minute.

> **Anna**  
> The screen?

> **Maksym**  
> No. You guys.

That morning Solomiia brought in a printout of the [dashboard sketch](index.md). In the corner, in Marta Petrivna’s handwriting, were the words “What about cooking oil?”

“I’ll make her the same chart for oil.”

“Then she’ll ask for flour,” Anna said.

Solomiia had already reached for the mouse. She let go.

“Let me make it so she can choose for herself.”

The sketch compared two months in three cities. Here Marta will be able to choose a product, regions and years. We’ll start with **Streamlit**. Solomiia will write a Python file and see the result in a browser.

On this page we start from an empty folder, build the dashboard "Bread by region" on the book's data (`data/wfp_food_prices_ukr.csv`) and take it all the way to deployment. Each step is a separate working file in the [`streamlit-bread-dashboard`](https://github.com/NikoriakViktor/streamlit-bread-dashboard) repository: run it, look at what changed, and only then read the explanation.

<!-- en-only -->
!!! info "The app speaks Ukrainian"
    The dashboard is a real app with a Ukrainian interface, so the code on this page keeps its Ukrainian labels and messages: the screenshots and the tests depend on them. The words you will see most often:

    | In the app | Meaning |
    |---|---|
    | `Хліб по областях` | Bread by region |
    | `Фільтри` | Filters |
    | `Товар` | Product |
    | `Області` | Oblasts (regions) |
    | `усі області` | all regions |
    | `Період` | Period |
    | `Скинути фільтри` | Reset filters |
    | `Куди везти` · `Динаміка` · `Таблиця` | Where to deliver · Trend · Table |
    | `грн` | hryvnia (UAH) |

<!-- /en-only -->
Here is what you will get at the end:

![The final app: filters on the left, three KPIs and bars of the bread price change by region, Kherson oblast +149.7%](img/st_app_regions.png)

The answer the dashboard gives Marta Petrivna with the default settings (bread made of first grade flour, 2021 → 2025): **bread became 93.6% more expensive on average, fastest in Kherson (+149.7%), Khmelnytskyi (+148.1%) and Lviv (+133.7%) oblasts**. Donetsk, Luhansk and Odesa oblasts drop out of the comparison: WFP has no prices for them for 2025.

We do not repeat the theory. There are reference pages for it: [Streamlit: all functions](../reference/streamlit.md) and [Streamlit from zero](../reference/streamlit_zero_to_hero.md) on another dataset. Here we practise on the book's data.

## Which tools and why { #tools }

| Tool | What it does in the dashboard | Why Anna chose it | When to take something else |
|---|---|---|---|
| **pandas** | reads the WFP prices, filters, computes means and the change in % | already familiar from chapters 1–4, and the answers were computed with it | the file does not fit into memory: DuckDB from [chapter 5](../05_duckdb_data_lake.ipynb) |
| **Streamlit** | turns a script into a page with filters | the interface is in Python, no HTML; the first screen takes a few lines | many dependent filters: [Dash](dash.md) |
| **Plotly** | draws lines and bars | Marta Petrivna hovers the cursor and sees the region and the price | a chart for printing: Matplotlib |
| **`st.cache_data`** | reads the CSV once | without it a file of 112,259 rows is read on every click | a database connection: `st.cache_resource` |
| **`st.session_state`** | keeps the filters between clicks and pages | ordinary variables disappear after a rerun | data for years: a database |
| **pytest and `AppTest`** | check the calculations and the page | a mistake in the percentages will send the truck to the wrong place | — |
| **Community Cloud** or **Docker** | give a link | the cloud needs no server of your own; Docker when you have a server | — |

The code is split on the same principle: `bread_data.py` computes and knows nothing about the screen, `charts.py` draws, and the Streamlit files only connect them. So you can check a calculation without a browser and change a chart without touching the numbers.

## What we build { #plan }

| Step | File | Topic | What appears |
|---|---|---|---|
| 1 | `step_01_hello.py` | environment and launch | a title and a caption |
| 2 | `step_02_rerun.py` | **the rerun model** | a year slider and a log in the terminal |
| 3 | `step_03_cache.py` | data and `st.cache_data` | a table of prices, the CSV is read once |
| 4 | `step_04_filters.py` | filters in the sidebar | product, regions, period |
| 5 | `step_05_kpi.py` | KPI `st.metric` | three cards with a delta |
| 6 | `step_06_charts.py` | Plotly charts | the trend and bars by region |
| 7 | `step_07_table.py` | table and CSV | `column_config`, `st.download_button` |
| 8 | `step_08_layout.py` | layout | tabs and columns, a wide page |
| 9 | `step_09_state.py` | **state** | a "Reset filters" button |
| 10 | `streamlit_app.py`, `app_pages/` | several pages | the menu "Where to deliver · Trend · Table" |
| 11 | `.streamlit/config.toml` | theme | the app's colours |
| 12 | `tests/` | tests | `pytest` and `AppTest` |
| 13 | `requirements.txt`, `Dockerfile` | deployment | Community Cloud or Docker |

How the final app works, from the CSV to the browser:

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    CSV[("data/<br>wfp_food_prices_ukr.csv")] --> READ["bread_data.read_prices<br>16,671 rows, 8 products"]
    READ --> CACHE["app_data.load_prices<br>@st.cache_data"]
    UI["streamlit_app.py<br>filters in the sidebar"] --> STATE["st.session_state<br>commodity, oblasts, years"]
    CACHE --> SEL["app_data.current_selection<br>filter_prices, change_by_oblast"]
    STATE --> SEL
    SEL --> NAV{"st.navigation<br>which page?"}
    NAV --> P1["regions.py<br>KPIs + bars"]
    NAV --> P2["trend.py<br>monthly lines"]
    NAV --> P3["table.py<br>table + CSV"]
    P1 --> CH["charts.py<br>Plotly: grey + accent"]
    P2 --> CH
    CH --> BR["browser<br>localhost:8501"]
    P3 --> BR

    class CSV,READ,SEL,P1,P2,P3,CH step
    class CACHE success
    class STATE warning
    class NAV decision
    class UI,BR step
```

The logic (`bread_data.py`, `charts.py`) knows nothing about Streamlit: an ordinary `pytest` checks it. The Streamlit files only read the widgets and show the result. This separation is the same idea as in the reference page, section ["Architecture: the interface apart from the logic"](../reference/streamlit.md#architecture).

## Environment { #setup }

“I made an empty folder. Do I need another one inside it with the project name?”

“Open a terminal in the empty folder. After the first command, take a look inside.”

`git clone` downloads the project into a new folder called `streamlit-bread-dashboard`. The `cd` command takes the terminal into that folder. It contains `requirements.txt`, the list of libraries. If you’ve already downloaded the project and opened a terminal alongside that file, start by creating `.venv`.

You need Python 3.12, as in the whole book, and a clone of the dashboard repository. It is self-contained: the code, the data in the `data/` folder, the tests and the `Dockerfile` are all together, so you do not have to download the whole book.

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

`requirements.txt` has three libraries, and the app needs nothing more. The versions are exact (`==`), so that the server gets the same ones the tests checked:

```text
streamlit==1.69.0
plotly==7.3.0
pandas==3.1.2
```

Check the installation:

```bash
streamlit version
```

```text
Streamlit, version 1.69.0
```

If the shell says there is no `streamlit` command, the virtual environment is not activated. You can run the same thing through the interpreter: `python -m streamlit run ...` (on Windows, `py -m streamlit run ...` or `.venv\Scripts\python -m streamlit run ...`).

The project structure we will arrive at:

```text
streamlit-bread-dashboard/
├── .streamlit/config.toml   ← theme (step 11)
├── app_pages/               ← pages (step 10)
│   ├── regions.py
│   ├── trend.py
│   └── table.py
├── data/                    ← WFP prices
├── tests/                   ← tests (step 12)
├── app_data.py              ← cache and filters for all pages
├── bread_data.py            ← data: no Streamlit
├── charts.py                ← Plotly charts
├── step_01_hello.py … step_09_state.py
├── streamlit_app.py         ← the final app
├── requirements.txt
└── Dockerfile
```

---

## Step 1. The first run { #step-1 }

“It opened! Where’s the bread?”

“Which line of your file was supposed to read the prices?”

Solomiia read the file again. A title and two lines of text. All three were there. Enough for a first run.

The first file is three lines of text. The goal of this step is to make sure the environment works and to remember the run command.

```python
# step_01_hello.py — first run: a page of three lines
import streamlit as st

st.title("Хліб по областях")
st.write("Дашборд для Марти Петрівни: куди фонд «Хлібний кошик» везе хліб першим і чому.")
st.caption("Дані: WFP, ціни на регіональних ринках України.")
```

The three strings are Ukrainian for "Bread by region", "A dashboard for Marta Petrivna: where the Bread Basket fund delivers bread first and why" and "Data: WFP, prices at regional markets of Ukraine".

```bash
streamlit run step_01_hello.py
```

In the terminal (shortened):

```text
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
```

The browser opens by itself; if not, open `http://localhost:8501`. To stop the server, press `Ctrl+C` in the terminal.

![Step 1: the title "Хліб по областях", a line about Marta Petrivna and a caption about the data](img/st_01_hello.png)

`streamlit run` starts a web server, runs the file and turns every `st.*` call into a page element. More about launching is in the reference page, section ["Your first app and how to run it"](../reference/streamlit.md#run).

!!! warning "Typical mistake: `python step_01_hello.py`"
    If you run the file with plain `python`, there will be no page. The script runs in the terminal without a server, and Streamlit only warns you:

    ```text
    Warning: to view this Streamlit app on a browser, run it with the following
      command:

        streamlit run step_01_hello.py [ARGUMENTS]
    ```

    A few more lines `missing ScriptRunContext! This warning can be ignored when running in bare mode.` follow. The fix is `streamlit run step_01_hello.py`.

---

## Step 2. The rerun model { #step-2 }

Remember the [call to the school](index.md#dispatch)? Solomiia put `print("start")` above the time selector in `projects/dispatch/streamlit_app.py`. The terminal printed `start` on the first run.

“Now I’ll pick 10:03. We’ve already passed the line at the top, so it won’t print again.”

It did.

“Then why is School still selected? If the file starts over, who remembers what I chose?”

Anna turned to a blank page in her notebook. She left a tab marked School on the cover.

“Write the report again. Who’s it for?”

“The school. The tab’s still there. Oh, the selection survived the new run. I just have to read it again and calculate the result.”

In this app a widget change triggers a **script rerun**. Streamlit keeps the widget selection in the session. When the script reaches the same `selectbox` with key `place` again, it gets the current value.

Solomiia tested it herself. She changed only the date to November 4. School stayed selected. A warning about the missing log replaced yesterday’s four parcels.

**Try it with prices now.** What will run again if you change only the year?

Taras pulled up a chair.

“When Marta Petrivna moves the slider, does Python wait for her like it does for `input()`?”

“Let’s see.” Solomiia put a `print` at the very top of the file. “If it starts over, we’ll see it in the terminal.”

This is the most important step. We add a year slider and print to the terminal what happens on every action. For now we read the data with the `read_prices()` function from `bread_data.py` (we will look at it in step 3), **without a cache**.

```python
# step_02_rerun.py — the rerun model: every action runs the file from the first line
import time

import streamlit as st

from bread_data import num, read_prices

started = time.perf_counter()
prices = read_prices()  # no cache: we read the CSV on every rerun
print(f"▶ скрипт стартував: read_prices() {time.perf_counter() - started:.2f} с, {len(prices)} рядків")

st.title("Хліб по областях")

year = st.slider("Рік", 2019, 2026, 2025)
print(f"  slider повернув {year}")

bread = prices[(prices["commodity"] == "Bread (first grade flour)") & (prices["year"] == year)]
st.write(f"Хліб першого ґатунку в {year} році: у середньому **{num(bread['price'].mean(), 2)} грн/кг**.")
```

The messages say `script started` (`скрипт стартував`), `slider returned` (`slider повернув`) and "first grade bread in year N: on average X UAH/kg".

```bash
streamlit run step_02_rerun.py
```

🤔 **Predict first:** Anna opens the page and moves the slider one year back twice. How many times will the line `▶ скрипт стартував` appear in the terminal?

1. Once: the file runs when the page opens, and the slider only changes a number.
2. Twice: once for each slider move.
3. Three times: on opening and after each move.

We opened the page and moved the slider one year back twice. In the terminal:

```text
▶ скрипт стартував: read_prices() 0.06 с, 16671 рядків
  slider повернув 2025
▶ скрипт стартував: read_prices() 0.06 с, 16671 рядків
  slider повернув 2024
▶ скрипт стартував: read_prices() 0.05 с, 16671 рядків
  slider повернув 2023
```

??? success "Check yourself"

    Option 3: three times. `AppTest` (step 12), which runs the file without a browser, gives the same: opening and two slider changes give three `▶ скрипт стартував` lines, and the CSV is read again every time. Python does not wait for the slider: every action runs the file from the first line, and `st.slider` simply returns the current value.

Every widget change **runs the whole file again, from the first line to the last**: three times "script started", three CSV reads. `st.slider` does not "wait" for the user: it returns the current value, and the code below works with it like with an ordinary variable.

What happens during one user action:

```mermaid
sequenceDiagram
    participant U as Marta Petrivna
    participant B as browser
    participant S as Streamlit server
    participant P as step_02_rerun.py
    U->>B: moves the slider to 2024
    B->>S: WebSocket: slider = 2024
    S->>P: run the file from the first line
    P->>P: read_prices(): CSV from disk, 0.06 s
    P->>S: st.title, st.slider → 2024, st.write
    S-->>B: new page elements
    B-->>U: "on average … UAH/kg" for 2024
```

The rest of the page follows from this: expensive operations must be cached ([step 3](#step-3)), and values that must survive a rerun go into `st.session_state` ([step 9](#step-9)). Details are in the reference page, section ["The main idea: the script reruns from top to bottom"](../reference/streamlit.md#rerun).

??? question "Check yourself"

    How many times will `read_prices()` run if you open the page and move the slider five times?

??? success "Answer"

    Six: once on opening and once for each change. 0.06 s is a trifle, but with a file of a million rows or a database query every click would wait for seconds.

---

## Step 3. Data and cache { #step-3 }

“If we save the table, we’ll save Marta’s choice too,” Solomiia decided.

Anna asked Taras to open the same app on his phone. Marta Petrivna kept two years on her screen. Taras picked one. Each saw a different chart.

“I thought the server kept one answer ready for everyone. How can they have different numbers, then? And if there are two answers, how do I know how often we read the file?”

“Hand me two bookmarks.” Anna opened a book. “I’m starting on page ten. How about you?”

Solomiia slipped hers in at page twenty.

“We share the book. So I can keep the whole table handy and let each person pick their own years. I’ll filter it after I read it.”

“We call the place we keep a function’s result a **cache**. **Session state** keeps track of your page.”

Solomiia turned to the reset button.

“Then I’ll just take Marta’s bookmark out. Taras won’t even notice.”

**Test her prediction.** Find the two `print` calls in step 3. One is inside `load_prices`, the other outside it. Start with an empty cache and rerun the script without editing it. Which message appears twice? In [step 9](#step-9), open two sessions and reset the years in just one.

Before you read `@st.cache_data`, recall [Python decorators](https://nikoriak.dev/python-fundamentals/en/03_functions/05_decorators/): a wrapper decides when to call the original function. If the data no longer fits into a convenient DataFrame, the next level is [DuckDB and a data lake](../intro_duckdb.md).

After step 2 Anna asks herself: "The file is read on every click. Now this is 0.06 s, but what if Taras keeps adding data until there are a million rows?" Before speeding anything up, she separates two things: **where** the data comes from and **how many times** to read it.

Now the data layer. Everything to do with pandas lives in `bread_data.py`, with no `st.*` at all. The two most important functions find the `data/` folder and read the prices:

```python
# bread_data.py (fragment)
PRICES_FILE = "wfp_food_prices_ukr.csv"

# WFP regional markets with full years start in 2019 (2018 has only December).
FIRST_DATE = "2019-01-01"

# ...

def find_data_dir(start: Path | None = None) -> Path:
    """Walks up from this file until it finds the data/ folder with the WFP prices."""
    here = (start or Path(__file__)).resolve()
    for folder in [here, *here.parents]:
        candidate = folder / "data"
        if (candidate / PRICES_FILE).exists():
            return candidate
    raise FileNotFoundError(
        f"Не знайшов data/{PRICES_FILE} вище за {here}. "
        "Файл лежить у папці data/ цього репозиторію."
    )


def read_prices(data_dir: Path | None = None) -> pd.DataFrame:
    """Reads the WFP prices and keeps the regional markets from 2019 on (no National Average)."""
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

All of this is familiar from chapters 1 and 4: `usecols` and `parse_dates` in `read_csv`, a filter that removes National Average (an empty `admin1` is the country average, which WFP kept only until 2017), and translation of region names with the `OBLAST_UA` dictionary. `COMMODITY_UA` holds the eight products of the set with their Ukrainian labels. The error message says: "I did not find data/… above …; the file is in the data/ folder of this repository."

In the Streamlit file we wrap the reading with the `st.cache_data` decorator:

```python
# step_03_cache.py — the data is read once: st.cache_data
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

(`Читаю ціни WFP…` means "Reading the WFP prices…"; the printed line means "load_prices(): reading the CSV from disk".)

🤔 **Predict first:** Anna opens the page and reloads it twice (`F5`). How many times will `load_prices(): читаю CSV з диска` be printed?

1. Three times: the script still runs from the first line.
2. Once.
3. Not at all: the decorator hides the `print`.

We opened the page and reloaded it twice (`F5`). In the terminal:

```text
▶ скрипт стартував
  load_prices(): читаю CSV з диска
▶ скрипт стартував
▶ скрипт стартував
```

??? success "Check yourself"

    Option 2. The script runs three times (three `▶ скрипт стартував`), but the body of `load_prices()` runs only the first time. After that `st.cache_data` sees the same function with the same arguments and returns the saved result without entering the function body. That is why the `print` inside is silent.

The script ran three times, the CSV was read once.

!!! success "How much it gives: measurements"
    We measured both variants on the same computer (Streamlit 1.68, pandas 3.1, `time.perf_counter`):

    | What | Time |
    |---|---|
    | `read_prices()`: reading the CSV, as in step 2 on every click | 42–60 ms |
    | a repeated call of the cached `load_prices()` | 0.3–0.9 ms |

    The cache is 50–150 times faster, and so is every click of Marta Petrivna. Five slider moves without the cache mean six file reads, with the cache one. With a million rows the difference would be not milliseconds but seconds on every click. The cache is shared by all users and browser tabs: a second person who opens the dashboard will not wait for the file to be read either.

![Step 3: 16,671 rows, 24 regions, period 01.2019–08.2026 and the first 10 rows of the table](img/st_03_cache.png)

The rule from the reference page, section ["Caching: `st.cache_data` and `st.cache_resource`"](../reference/streamlit.md#cache): cache the expensive **source** (reading the file), and do the cheap filtering outside the cached function. Then the cache has one entry, not one entry for every filter combination.

!!! warning "Typical mistake: `FileNotFoundError` because of a relative path"
    The simplest reading code is `pd.read_csv("data/wfp_food_prices_ukr.csv")`. The path `data/...` is counted from the **current terminal folder**, not from the script file. From the project folder this works. If you start from the folder above, `streamlit run streamlit-bread-dashboard/streamlit_app.py`, you get a red block on the page:

    ```text
    FileNotFoundError: [Errno 2] No such file or directory: 'data/wfp_food_prices_ukr.csv'
    ```

    The fix is to build the path from `__file__`, like `find_data_dir()` above. Then the app works from any folder: `streamlit run streamlit_app.py` in the project folder and `streamlit run streamlit-bread-dashboard/streamlit_app.py` from the folder above.

---

## Step 4. Filters in the sidebar { #step-4 }

Marta Petrivna asks: "Can I look at oil myself, without you?" Anna turns this into the language of code: "What must a widget return so that an ordinary pandas function, which knows nothing about Streamlit, can keep working?" From step 2 she already knows: a widget returns just a value.

Marta Petrivna wants to choose the product, regions and years herself. Widgets inside `with st.sidebar:` go into the side panel; each one returns a value that we pass on to an ordinary pandas function.

```python
# step_04_filters.py — filters in the sidebar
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

The labels: `Фільтри` = Filters, `Товар` = Product, `Області` = Regions, `усі області` = all regions, `Період` = Period. The last message counts the rows.

Three details worth noticing:

- `format_func=COMMODITY_UA.get`: the list shows `Хліб із борошна першого ґатунку` ("Bread made of first grade flour"), but the widget returns the key `"Bread (first grade flour)"`, which we use to filter the data.
- An empty `st.multiselect` means "all regions": that is the agreement in `filter_prices`. 24 regions selected by default would take half of the panel.
- A tuple `(2021, 2025)` as the value turns the slider into a range: it returns two years.

The filtering itself is in `bread_data.py`:

```python
# bread_data.py (fragment)
def filter_prices(
    prices: pd.DataFrame,
    commodity: str,
    oblasts: list[str],
    years: tuple[int, int],
) -> pd.DataFrame:
    """Rows of one product for the years; an empty list of regions means all regions."""
    mask = (prices["commodity"] == commodity) & prices["year"].between(*years)
    if oblasts:
        mask &= prices["oblast"].isin(oblasts)
    return prices[mask]
```

![Step 4: filters in the sidebar, 1,348 rows of first grade bread for 2021–2025](img/st_04_filters.png)

What each widget returns and what traps they have is in the reference page, section ["Input widgets"](../reference/streamlit.md#widgets).

---

## Step 5. KPI: three numbers on cards { #step-5 }

Anna remembered the request from that morning.

“Mind if I record a minute for Maksym?”

“What should I say?” Taras sat up straight.

“He just wanted to hear us work.”

All three fell silent. Anna was the first to laugh.

“I’ve got 1,348 rows here,” Solomiia finally said. “What do I keep at the top?”

“How much time does Marta Petrivna have?”

“A minute. I’d put the average price of bread and the percentage change on the first card. On the second, the region with the biggest increase.”

“And the third card?”

The kettle began to rumble. Solomiia scrolled through the table. Anna opened her mouth to give her a hint, then picked up her cup instead.

“How many regions we could compare,” Solomiia said at last. “I’m looking at two years and the row counts are different.”

The phone read one minute and seven seconds. Anna sent the whole recording.

**The naive attempt.** The first thing that comes to mind is the average bread price over all regions for 2021 and for 2025, and their ratio. Anna does exactly that, and Taras asks at once: "Wait, do you have as many regions for 2025 as for 2021?" No: for 2021 there are prices from 24 regions, for 2025 from 21 (Donetsk, Luhansk and Odesa oblasts drop out). Here is what this does to the answer (mean of the regional means, first grade bread):

| Period | Mean over all regions present in each year | Only regions with both years |
|---|---|---|
| 2021 → 2025 | +94.1% (24 and 21 regions) | +93.6% (21 regions) |
| 2019 → 2025 | +141.4% (24 and 21 regions) | +137.7% (21 regions) |

For 2021 → 2025 the difference is half a percentage point, for 2019 → 2025 it is already 3.7. The prices are the same, only the set of regions changed. Marta Petrivna, moving the slider, would see a "jump" that never happened at the markets. That is why the functions below compare only regions that have both years. First, the functions in `bread_data.py`:

```python
# bread_data.py (fragment)
def change_by_oblast(filtered: pd.DataFrame, years: tuple[int, int]) -> pd.DataFrame:
    """Average price in the first and last year of the period and the change in %, largest first.

    A region with no data for one of the two years drops out of the comparison.
    """
    first, last = years
    empty = pd.DataFrame(columns=["oblast", "price_first", "price_last", "change_pct"])
    if first >= last:
        return empty  # one year: there is nothing to compare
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
    """Numbers for the KPI row from the change_by_oblast table.

    We count only regions that have both years: otherwise the mean would "jump"
    when an expensive or cheap region leaves the sample, although prices did not change.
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

This is the same `pivot_table` as in the task ["Try it yourself"](../intro_pandas.md#practice) in the pandas part: the average price per year in each region, the change in percent, sorting. Now its result becomes cards.

What is new compared with step 4 (the full file is `step_05_kpi.py`):

```python
# step_05_kpi.py — the KPI row: st.metric with a delta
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

The cards are labelled `Середня ціна` (Average price), `Найбільше зростання` (Largest growth) and `Областей у порівнянні` (Regions in the comparison). The warning says: "Choose a period of at least two years and regions that have prices for both years", with the title "Nothing to compare".

![Step 5: KPIs — 45.08 UAH/kg (+93.6% since 2021), largest growth — Kherson oblast (+149.7%), 21 regions in the comparison](img/st_05_kpi.png)

- **`delta_color="inverse"`.** By default `st.metric` paints growth green, "good". For the price of bread growth is bad news, so we flip the colours: an arrow pointing up becomes red.
- **The delta is a string** `"+93,6% до 2021"` ("+93.6% since 2021"). Streamlit decides the arrow and colour by the first character: `-` means down, anything else means up. The function `num(..., sign=True)` adds the sign and writes a comma instead of a point.
- **`st.stop()`** stops the script: if there is nothing to compare (a period of one year), the user sees an explanation instead of a `KeyError` or empty cards.
- **The mean is only over the 21 regions with both years.** If we computed the 2021 mean over 24 regions and the 2025 mean over 21, the change would depend on which regions disappeared from the data, not on prices.

---

## One minute and seven seconds { #one-minute }

That evening Anna got a reply.

> **Maksym**  
> You held out a long time.

> **Anna**  
> I didn’t give her a hint in the end.

> **Maksym**  
> I know. I nearly blurted it out for you.

Anna smiled. “Typing…” appeared again, then vanished. A minute later another message came through.

> **Maksym**  
> Anna, when the kettle boiled, I forgot where I was for a second.

Anna played the recording again. She could hear herself setting the cup down on the table.

> **Anna**  
> Want me to record another one tomorrow?

> **Maksym**  
> Yes. I’ll have my tea with you.

Anna had just put her phone down when another line came in from the front.

> **Maksym**
>
> Just sit a little closer to the phone. I can hear everyone else. I can barely hear you.

Anna moved her cup to the place where she used to set his. Her phone was lying there by the socket.

## Step 6. Plotly charts { #step-6 }

“I wrote ‘Where bread prices rose the most’.”

“What if Marta chooses oil?”

Solomiia went back to the filter. She changed the product, then the years. Now she had a simple test for each chart. Take a screenshot without the sidebar. Can you tell what’s being compared, over what period and in what units?

Two answers to two questions: "how did the price move" (a line) and "where is the largest growth" (bars). The charts are in `charts.py`, in the book's style: grey context, one accent colour, and **the title is a conclusion**, not a description.

```python
# charts.py
"""Plotly charts for the dashboard: grey context and one accent colour, as in the book."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

ACCENT = "#d46b2b"  # the "bread" orange from the Matplotlib chapter, a bit darker: contrast 3.5 : 1 with white
GREY = "#c8c8c8"


def _clean(fig: go.Figure) -> go.Figure:
    """Removes the extras: legend, x grid, wide margins."""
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
    """Grey lines of the regions and an orange mean: you see both the general movement and the spread."""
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
    """Price change by region: the first top regions in the accent colour, the rest in grey."""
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

The titles are built from Ukrainian templates: the first says "The average price rose (or fell) from X to Y UAH/unit (×N)", the second "Fastest rise in …" or, if everything became cheaper, "Everything became cheaper, the smallest drop in …".

The titles are computed from the data: choose oil, and the title itself says where its growth is the largest. The accent goes to the three leaders, because Marta Petrivna needs several directions for the truck, not one.

What is new compared with step 5: two calls of `st.plotly_chart` and a caption about regions without data.

```python
# step_06_charts.py — Plotly charts: price trend and regions
# ...
trend = trend_chart(monthly_by_oblast(filtered), monthly_mean(filtered), unit)
st.plotly_chart(trend, alt=trend.layout.title.text)

bars = change_chart(table, years)
st.plotly_chart(bars, alt=bars.layout.title.text)
if missing := missing_oblasts(filtered, table):
    st.caption("Без даних за обидва роки, тому не в порівнянні: " + ", ".join(missing) + ".")
```

The caption means "No data for both years, so not in the comparison: …".

![Step 6: the line "Середня ціна зросла з 22 до 48 грн/кг (×2,2)" (the average price rose from 22 to 48 UAH/kg) and bars with the three leaders in orange](img/st_06_charts.png)

- `st.plotly_chart` draws an ordinary Plotly figure from chapter 3, with hover tooltips, zoom and saving as PNG. By default it takes the full width of the column.
- `alt=` is the name of the chart for a screen reader. We pass the same conclusion title.
- The line compares **months** (January 2021 → December 2025), and the KPI compares **yearly averages**. So "×2.2" on the line and "+93.6%" on the card are different numbers, and both are correct.

Other ways of drawing (the built-in `st.line_chart`, Matplotlib, Altair) are in the reference page, section ["Data and charts"](../reference/streamlit.md#data).

---

## Step 7. A table and a CSV download { #step-7 }

Marta Petrivna asks: "And how do I send these numbers to the donors? They will not open a screenshot in Excel."

Marta Petrivna forwards the numbers to the donors, so under the charts there is a table that can be downloaded. `column_config` sets readable column names, number formats and a progress bar instead of a bare percentage.

🤔 **Predict first:** on the screen a column is called `Область` ("Oblast", region). What will be in the first line of the downloaded CSV?

1. `Область,2021, грн/кг,2025, грн/кг,Зміна, %`, like on the screen.
2. `oblast,price_first,price_last,change_pct`, like in the DataFrame.

What is new compared with step 6:

```python
# step_07_table.py — a table with column_config and a CSV download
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

The texts: `Таблиця для звіту` = Table for the report, `Зміна, %` = Change, %, `Завантажити CSV` = Download CSV.

![Step 7: a table with the column names "Область", "2021, грн/кг", "2025, грн/кг", change bars and a "Завантажити CSV" button](img/st_07_table.png)

??? success "Check yourself"

    Option 2. The CSV is made by `table.to_csv(...)`, and `table` is the same DataFrame with the columns `oblast`, `price_first`, `price_last`, `change_pct`. `column_config` lives only in `st.dataframe` and knows nothing about the file. If the donors need other names, rename the columns with `table.rename(columns=...)` before `to_csv`.

- `column_config` changes only the **display**: in the DataFrame the columns stay `price_first`, `change_pct`, and these names go into the CSV.
- `encode("utf-8-sig")` adds a BOM mark at the start of the file. By it Excel recognises UTF-8 and shows the Cyrillic region names correctly.
- `csv_name("Bread (first grade flour)", (2021, 2025))` gives `bread_first_grade_flour_2021_2025.csv`, a name without spaces and brackets.

Tables, editing and row selection are in the reference page, section ["Data and charts"](../reference/streamlit.md#data); other ways to hand out a file are in the section ["Files: upload and download"](../reference/streamlit.md#files).

---

## Step 8. Layout: tabs and columns { #step-8 }

The page has grown long: KPIs, two charts, a table. Marta Petrivna must see the main thing without scrolling. Anna leaves the KPIs at the top and puts the rest into tabs: the first is `Області` ("Regions"), because it answers "where to deliver".

🤔 **Predict first:** Marta Petrivna opened the page on the `Області` tab and does not look at `Динаміка` ("Trend"). How many Plotly charts does Python build on every rerun?

1. One: only the visible tab.
2. Two: both the bars and the line.

What is new compared with step 7:

```python
# step_08_layout.py — layout: KPIs on top, the rest in tabs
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
            # ... the same column_config as in step 7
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

The tabs are `Області` (Regions), `Динаміка` (Trend) and `Таблиця` (Table). The caption under the button says: "The file opens in Excel with Cyrillic letters: UTF-8 encoding with BOM."

![Step 8: a wide page, KPIs in a row and the tabs "Області · Динаміка · Таблиця"](img/st_08_tabs.png)

- `st.set_page_config(layout="wide")` makes the page as wide as the window and sets the name and icon of the browser tab. The `:material/...:` icons are Material Symbols.
- `st.columns([3, 1])` gives two columns with widths in the ratio 3 : 1.
- `width="stretch"` stretches the button to the full width of the column (by default buttons are narrow, the size of their text).

??? success "Check yourself"

    Option 2. `AppTest` for `step_08_layout.py` finds three tabs on the page and **two** `plotly_chart` elements, although only one tab is open. The `with tab_...:` blocks are ordinary code, and Python runs all of them; a tab only hides the result in the browser.

!!! tip "Tabs do not save computation"
    `st.tabs` only hides content: on every rerun Python runs the code of **all** tabs, and the browser gets both charts. Here this is cheap. If a tab holds something heavy (a database query, a model), move it to a separate page ([step 10](#step-10)) or switch it on with `st.segmented_control` and an `if`.

All containers (`st.sidebar`, `st.columns`, `st.tabs`, `st.expander`, `st.container`) are in the reference page, section ["Layout: sidebar, columns, tabs"](../reference/streamlit.md#layout).

---

## Step 9. State: a "Reset filters" button { #step-9 }

Marta Petrivna has clicked regions, changed years, and asks: "How do I put everything back as it was?" Anna asks herself a harder question: "The script starts from the first line every time. How can one button change the values of **other** widgets, and where do these values live between reruns?"

A "Reset filters" button must change the values of **other** widgets. For this the widgets get a `key`, and their values live in `st.session_state`, a dictionary that survives reruns.

**The naive attempt.** Anna already knows about `key` and `st.session_state` and writes the most obvious thing: under the multiselect, `if st.button("Скинути фільтри"):`, and inside it `st.session_state["oblasts"] = []`.

🤔 **Predict first:** Marta Petrivna chose Lviv oblast and presses "Reset filters" (`Скинути фільтри`). What happens?

1. The multiselect is cleared.
2. Nothing: it will be cleared only on the next click.
3. An error appears on the page.

What is new compared with step 8:

```python
# step_09_state.py — state: filter values in st.session_state and a "Reset" button
# ...
DEFAULTS = {"commodity": "Bread (first grade flour)", "oblasts": [], "years": (2021, 2025)}
for name, value in DEFAULTS.items():
    st.session_state.setdefault(name, value)


def reset_filters():
    """Button callback: runs BEFORE the rerun, so the widgets are not created yet."""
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

![Step 9: a "Скинути фільтри" button appeared under the filters](img/st_09_state.png)

The order of events after a click:

1. Streamlit calls the `reset_filters` callback **before** the script reruns.
2. The callback writes the default values into `st.session_state["commodity"]`, `["oblasts"]`, `["years"]`.
3. The script runs from the first line, and the widgets with these `key`s show the new values.

The default values now live in one place, `DEFAULTS`. The widgets themselves no longer have them (`st.slider("Період", 2019, 2026, key="years")`, without `(2021, 2025)`).

??? success "Check yourself"

    Option 3. We ran the naive version with `AppTest`: after choosing Lviv oblast and clicking the button the script fails with `StreamlitWidgetAlreadyInstantiatedError` (the full text is in the block below). The code inside `if st.button(...)` runs **after** the multiselect has already been created in this run, and the state of a created widget cannot be changed. The `on_click` callback runs **before** the rerun, when there are no widgets yet, so the version with `reset_filters` works.

!!! warning "Typical mistake: changing state after the widget is created"
    The intuitive code checks the button with `if` and clears the filter there:

    ```python
    oblasts = st.multiselect("Області", ["Львівська", "Херсонська"], key="oblasts")
    if st.button("Скинути фільтри"):
        st.session_state["oblasts"] = []
    ```

    After a click the page shows an error:

    ```text
    streamlit.errors.StreamlitWidgetAlreadyInstantiatedError: `st.session_state['oblasts']` cannot be modified after the widget with that key is instantiated. Assign `st.session_state['oblasts']` before creating the widget, or update it from an `on_change` or `on_click` callback, which runs before the widget is instantiated. ...
    ```

    At the moment `if st.button(...)` runs, the multiselect has already been created in this run. The fix is what the error text itself suggests: an `on_click` callback, as in `step_09_state.py`.

!!! warning "Typical mistake: a value both in `session_state` and in the widget argument"
    If you keep `st.slider("Період", 2019, 2026, (2019, 2026), key="years")` and at the same time write `years` into `st.session_state`, Streamlit takes the value from the state and warns:

    ```text
    The widget with key "years" was created with a default value but also had its value set via the Session State API.
    ```

    The default value must be in one place. We keep them in `DEFAULTS`.

Callbacks, `key` and state between reruns are in the reference page, sections ["State: `st.session_state`"](../reference/streamlit.md#state) and ["Callbacks: `on_click` and `on_change`"](../reference/streamlit.md#callbacks).

---

## Step 10. Several pages { #step-10 }

Anna looks through `step_09_state.py` and asks herself: "What here is needed by all tabs, and what only by one?" The filters and the data are needed by all, the charts each by its own tab. This is the line along which the file is cut into pages.

Tabs in one file are already crowded: `step_09_state.py` has grown to 104 lines. We split the final app into pages: `streamlit_app.py` is the entry point with filters and the menu, and each page is a separate file in `app_pages/`. The shared things (cache, filters, current selection) go into the `app_data.py` module, because pages run in their own namespace and do not see the functions from `streamlit_app.py`.

```python
# app_data.py
"""Shared by all pages: cached data, default filters, the current selection.

Pages from app_pages/ run in their own namespace and do not see the functions
from streamlit_app.py, so everything shared lives here.
"""

import streamlit as st

from bread_data import change_by_oblast, filter_prices, read_prices, unit_of

DEFAULTS = {"commodity": "Bread (first grade flour)", "oblasts": [], "years": (2021, 2025)}


@st.cache_data(show_spinner="Читаю ціни WFP…")
def load_prices():
    return read_prices()


def init_filters():
    """Writes the default values into session_state once per session."""
    for name, value in DEFAULTS.items():
        st.session_state.setdefault(name, value)


def reset_filters():
    """Button callback: runs BEFORE the rerun, so the widgets are not created yet."""
    for name, value in DEFAULTS.items():
        st.session_state[name] = value


def current_selection() -> dict:
    """Data for the current filters from session_state; stops the page if there is nothing to compare."""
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

The entry point holds the filters in the sidebar (they are the same on all pages) and the menu at the top:

```python
# streamlit_app.py — the final app: filters for all pages + navigation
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

The menu has three pages: `Куди везти` (Where to deliver), `Динаміка` (Trend) and `Таблиця` (Table). Their `help` texts explain each one, and the sidebar caption says: "Data: WFP, regional markets, 01.2019–08.2026. The year 2026 is incomplete."

A page is an ordinary script without wrapper functions. For example, the trend page:

```python
# app_pages/trend.py — monthly price trend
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

The caption means "Hover over a grey line to see the region. Double click to restore the zoom."

`app_pages/regions.py` has the KPIs and bars from steps 5–6, `app_pages/table.py` the table and button from step 7; the full files are in the [repository](https://github.com/NikoriakViktor/streamlit-bread-dashboard/tree/main/app_pages).

```bash
streamlit run streamlit_app.py
```

![The "Динаміка" (Trend) page: the menu at the top, grey lines of the regions and the orange mean, the title "Середня ціна зросла з 22 до 48 грн/кг (×2,2)"](img/st_app_trend.png)

![The "Таблиця" (Table) page: prices for 2021 and 2025 by region, change bars and the CSV button](img/st_app_table.png)

- `st.navigation([...], position="top")` returns the chosen page, `page.run()` runs its file. The code before `page.run()` (filters, title) runs on **every** page.
- The filters are kept when you move between pages, because the entry point creates the widgets on every run, and their `key`s live in `st.session_state`.
- Page addresses come from the file names: `/trend`, `/table`; the first page is `/`.
- The folder is called `app_pages/`, not `pages/`: Streamlit scans a `pages/` folder by itself (the old way of multipage apps), and the two ways of navigation would conflict.

Another example of a multipage app and `st.query_params` is in the reference page, section ["Several pages"](../reference/streamlit.md#pages).

---

## Step 11. Theme and `.streamlit/config.toml` { #step-11 }

Marta Petrivna opens the dashboard and asks: "Why are the buttons the same colour as everyone's?" Anna wants colour in the dashboard to work as in the charts: orange means "bread" and "look here". You could put CSS into the page, but it breaks as soon as Streamlit changes its markup. So she takes the built-in theme: five lines in a file, no code at all.

The app colours are set by the `.streamlit/config.toml` file next to `streamlit_app.py`. It is already in the project folder, so you have seen the theme on all the screenshots: the orange slider and tabs.

```toml
# App theme. Streamlit reads this file from .streamlit/ next to streamlit_app.py.
[theme]
base = "light"
primaryColor = "#b5541c"          # a darker shade of orange: white text on a button is readable
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f5f5f5"
textColor = "#1a1a1a"
```

- **Where Streamlit looks for the file.** Streamlit 1.68 reads `.streamlit/config.toml` from the home folder, from the current terminal folder and from the folder of the main script; a later one overrides an earlier one. So the theme applies even if you start the app from the folder above (`streamlit run streamlit-bread-dashboard/streamlit_app.py`).
- **Contrast.** The chart accent `#e07b39` from the Matplotlib chapter has a contrast of 2.97 : 1 on white, which is not enough for white text on a button. For the theme we took `#b5541c` (4.94 : 1), for the charts `#d46b2b` (3.54 : 1, enough for bars and lines).
- You do not need to restart the server: Streamlit watches `config.toml`. We changed `primaryColor` while the server was running, and after reloading the page in the browser (`F5`) the slider changed colour.

`set_page_config`, secrets in `.streamlit/secrets.toml` and other settings are in the reference page, section ["Settings and secrets"](../reference/streamlit.md#config).

---

## Step 12. Tests { #step-12 }

“I changed `bread_data.py` yesterday,” Solomiia said. “I checked the last page this morning. Everything works.”

“Can I still choose oil in step four?”

Solomiia reached to open the fourth example and stopped.

“Anna, could I write down what to click and what I expect to see just once, then have Python check it for me?”

Two kinds of tests, for the two layers of the app:

- the **logic** (`bread_data.py`): ordinary `pytest`, without Streamlit;
- the **interface**: `streamlit.testing.v1.AppTest` runs the script without a browser or server, lets you "press" widgets and check what appeared.

```python
# tests/test_bread_data.py (fragment)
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
# tests/test_app.py (fragment)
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

- `at.multiselect(key="oblasts")` finds a widget by its `key`: one more reason to give widgets keys.
- `.run()` after each action is like a rerun in the browser.
- `test_every_step_runs` runs **every** step file: if a change in `bread_data.py` breaks step 4, the test shows it.
- `default_timeout=30`: by default `AppTest` waits 3 seconds, and the first import of Plotly on a slow machine can take longer.

```bash
pip install pytest
pytest
```

```text
.......................                                                  [100%]
23 passed in 2.79s
```

`pytest.ini` in the project folder adds it to `sys.path` (`pythonpath = .`), so the tests import `bread_data` without installing a package. More about `AppTest` is in the reference page, section ["Tests: `AppTest`"](../reference/streamlit.md#testing).

---

## Step 13. Deployment { #step-13 }

“I sent Marta Petrivna the link, but she can’t open it.”

“Read me the address.”

“`localhost`… Oh.”

On Marta’s phone, `localhost` means the phone itself. So far the app has been running on Solomiia’s laptop. To let Marta open it on the road, we’ll run the app on a server and give her its web address.

### Streamlit Community Cloud

A free hosting service from the Streamlit developers. It takes the code straight from a GitHub repository, so Marta Petrivna gets a link, and Anna updates the dashboard with an ordinary `git push`.

1. Make a **fork** of the [`streamlit-bread-dashboard`](https://github.com/NikoriakViktor/streamlit-bread-dashboard) repository into your GitHub account. The data is already inside.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. **Create app** → deploy an app from a GitHub repository (step by step with pictures in the [Community Cloud documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)).
4. Fill in the form:
    - **Repository**: `<your-account>/streamlit-bread-dashboard`;
    - **Branch**: `main`;
    - **Entrypoint file path** (the path to the main file): `streamlit_app.py`;
    - **App URL**: a short address, for example `bread-by-oblast`.
5. **Advanced settings** → **Python version**: `3.12`, as in the book. The app needs no secrets.
6. **Deploy**. The first run installs the dependencies from `requirements.txt`, so for the first minutes you will see a build screen with a log instead of the dashboard.

What the hosting takes from the repository:

| File | Why |
|---|---|
| `streamlit_app.py`, `app_pages/`, `app_data.py`, `bread_data.py`, `charts.py` | the app itself |
| `requirements.txt` | dependencies: Community Cloud looks for the dependency file in the folder of the main file, then in the root of the repository ([documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)) |
| `.streamlit/config.toml` | the theme; the hosting reads it only from the root of the repository ([documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization)) |
| `data/wfp_food_prices_ukr.csv` | the data |

The `step_*.py` files, `tests/` and `Dockerfile` are not used by the hosting; they do no harm.

Marta Petrivna opens the link on Monday morning, and instead of the dashboard there is a page with a button. Nothing is broken: after 12 hours without visitors the app **goes to sleep**, and anyone with the link can wake it up ([documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app)). For a learning project this is fine. If the screen must open instantly every time, you need your own server and Docker.

!!! warning "What to check before deployment"
    - Paths to data are built from `__file__`, not from the current folder ([step 3](#step-3)): on the server the working folder is different from yours.
    - `requirements.txt` has everything the app imports. What is not in the file is not on the server, even if it is installed locally.
    - Secrets (passwords, API keys) go only into **Advanced settings → Secrets**, never into the repository.

### Docker

If the dashboard must live on your own server, we build an image. The data lies next to the code, so the build context is the project folder itself:

```dockerfile
# docker build -t bread-dashboard .
# docker run --rm -p 8501:8501 bread-dashboard      → http://localhost:8501
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"
CMD ["streamlit", "run", "streamlit_app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
```

Next to it is `.dockerignore`: whatever is named there does not get into the image.

```text
.git
.venv
__pycache__
.pytest_cache
tests
docs
```

```bash
cd streamlit-bread-dashboard
docker build -t bread-dashboard .
docker run --rm -p 8501:8501 bread-dashboard
```

We built the image and started the container: `/_stcore/health` answered `ok`, and the "Where to deliver" page opened with the same numbers. `--server.address=0.0.0.0` is required: without it the server listens only inside the container.

More about deployment is in the reference page, section ["Deployment"](../reference/streamlit.md#deploy).

---

## Speed { #performance }

A dashboard on 16,671 rows works instantly, but it is worth forming good habits at once:

- **Cache the source, filter outside the cache.** `load_prices()` has one entry in the cache; `filter_prices` and `change_by_oblast` work with the DataFrame in memory on every click.
- **Read only what you need.** `usecols` in `read_csv` takes 6 columns out of 16, and the filter immediately drops extra products and years: of the 112,259 rows of the file, 16,671 stay in memory. By our measurement (`memory_usage(deep=True)`) this is 1.5 MB instead of 22.7 MB if we read the whole file.
- **A cached function returns a copy.** `st.cache_data` gives every call a copy of the DataFrame, so changes in one rerun do not spoil the cache for other users.
- **If the data is updated** (Taras adds a new CSV every week), add `ttl`: `@st.cache_data(ttl="1d")`, and the cache expires after a day.
- **When it becomes slow:** an `st.form` collects several filters into one submit, and `@st.fragment` reruns only a part of the page. Both are in the reference page, sections ["Forms: one submit instead of many reruns"](../reference/streamlit.md#forms) and ["Fragments: rerunning only a part of the page"](../reference/streamlit.md#fragment).

## Errors and problems { #troubleshooting }

| Problem | Cause | What to do |
|---|---|---|
| `python app.py` prints `Warning: to view this Streamlit app on a browser, run it with...` | the file was run without the Streamlit server | `streamlit run app.py` |
| `streamlit: command not found` / command not recognised | the virtual environment is not activated | activate `.venv` or run `python -m streamlit run ...` |
| `FileNotFoundError: ... 'data/wfp_food_prices_ukr.csv'` | a relative path is counted from the current terminal folder | a path from `__file__`, like `find_data_dir()` |
| every click is slow, the terminal shows a CSV read every time | the data is read without a cache | `@st.cache_data` on the reading function |
| `StreamlitWidgetAlreadyInstantiatedError` after the "Reset" button | `st.session_state[key]` was changed after the widget was created | an `on_click` or `on_change` callback |
| `The widget with key "years" was created with a default value but also had its value set via the Session State API.` | the default value is both in the widget argument and in `session_state` | keep the value in one place (`DEFAULTS`) |
| the KPI "jumps" although prices did not change | the mean is computed over different sets of regions in different years | compare only regions with both years (`dropna()` in `change_by_oblast`) |
| the page shows `Нема з чим порівняти` ("Nothing to compare") instead of the KPIs | a period of one year, or regions without prices for both years | widen the `Період` (Period) slider or change the regions |
| the filters reset when you go to another page | the widgets are created on the page, not in the entry point | widgets with `key` in `streamlit_app.py` before `page.run()` |
| the theme from `config.toml` did not apply | the file is not in `.streamlit/` next to the script or in the current folder, or the page was not reloaded | check the path `.streamlit/config.toml`, reload the page (`F5`) |
| the page does not open in the container | the server listens only on the container's `localhost` | `--server.address=0.0.0.0` and `-p 8501:8501` |
| `ModuleNotFoundError` on Community Cloud | the library is not in `requirements.txt` | add it to the file and `git push` |

## What's next { #next }

The same screen in Dash, with a layout and callbacks instead of rerunning the script, is built by Anna on the next page, ["Plotly Dash Tutorial: a Python Dashboard in 12 Steps"](dash.md). The theory of Dash is covered in the reference page ["Dash architecture"](../reference/dash_architecture.md) and in the section ["The Dash app"](../intro_pandas.md#architecture). If Anna wants to share the filters as a link, the next step is `bind="query-params"` in the widgets; if Taras starts adding data every week, `ttl` in the cache and DuckDB from [chapter 5](../05_duckdb_data_lake.ipynb) instead of the CSV.

## 🧭 Check your understanding { #check }

A week later Marta Petrivna uses the dashboard every day, and Taras, who also wants to learn, asks Anna questions. Try to answer yourself before you open the answer.

**1. Taras:** "Why don't you just read the CSV at the top of the file, like in a notebook? It worked there."

??? success "Answer"

    In a notebook a cell runs once. In Streamlit the file runs from the first line on **every** user action (step 2), so reading at the top of the file would repeat on every click. `st.cache_data` keeps the code top-down, but the function body runs only once for the same arguments.

**2. Marta Petrivna:** "Why does the card show 21 regions and not 24? Did you lose three regions?"

??? success "Answer"

    No: WFP has no 2025 prices for Donetsk, Luhansk and Odesa oblasts. If the 2021 mean were computed over 24 regions and the 2025 mean over 21, the change would depend on the set of regions, not on prices (the naive attempt in step 5: 141.4% against 137.7% for 2019 → 2025). So we compare only regions with both years and honestly write under the chart which ones dropped out.

**3. Taras:** "Why does the Reset button work through `on_click` and not through `if st.button(...)`? The second way is shorter."

??? success "Answer"

    Because `if st.button(...)` runs in the middle of the script, when the widgets with these `key`s have already been created in this run, and Streamlit forbids changing their state (`StreamlitWidgetAlreadyInstantiatedError`). The callback runs **before** the rerun, so the widgets are then created with the new values.

**4. Anna asks herself:** "Why don't `bread_data.py` and `charts.py` import `streamlit`?"

??? success "Answer"

    So that the logic can be checked with ordinary `pytest`, called from a notebook and moved to another framework (for example, Dash) without changes. The Streamlit files only read widgets and show the result; a fast test without a browser catches a calculation error.

**5. Taras:** "Why don't tabs make the dashboard faster, but separate pages do?"

??? success "Answer"

    The code of all tabs runs on every rerun (in step 8 `AppTest` sees two charts although one tab is open): a tab only hides the result. Of the `st.navigation` pages only the chosen one runs (`page.run()`), so heavy code on another page does not run until you go there.

## Practice { #practice }

There is no separate practice notebook for this chapter: practice here means changing the dashboard itself in your fork of the `streamlit-bread-dashboard` repository.

**Task.** Marta Petrivna asks for a fourth card on the "Where to deliver" page: **where the product became expensive the least**. Add it next to the three existing cards, and a test in `tests/test_bread_data.py` checking that for first grade bread 2021 → 2025 the smallest growth is in Sumy oblast, +55.2%.

??? tip "Hint"

    The `change_by_oblast` table is already sorted from the largest growth to the smallest, so the row you need is the last one: `table.iloc[-1]`. Add two keys to the `kpis()` dictionary (for example, `"slowest"` and `"slowest_pct"`), also in the `if table.empty` branch, with the value `None`. In `app_pages/regions.py` use `st.columns(4)` and a fourth `metric` with `delta_color="inverse"`.

    After the change `pytest` shows one red test, `test_first_page_answers_where_to_go`: it checks that there are exactly three cards. That is the test doing its job; add `"Найменше зростання"` ("Smallest growth") to its list. We checked this path: with the fourth card `AppTest` shows `Найменше зростання · Сумська · +55,2%`.

## What would you ask next? { #socratic-dialogue }

Taras turned the laptop towards Solomiia.

“Bread prices rose least in Sumy oblast. I’d send the truck there last.”

Solomiia glanced at Anna. Anna waited.

**Pause for a moment.** You’re in Solomiia’s place. What one question could help Taras test his decision? Put it into words before you read on.

“Taras, how many days will their bread last?”

“How would I know? All I’ve got here is prices.”

“How little would they have to have left for you to send the truck there first?”

“If they only had enough for today… I’d send it right now.”

“What would change on your chart?”

Taras ran his finger along the shortest bar.

“Nothing. Hang on. I’d be looking at the same 55.2% both times.”

Solomiia waited.

“Let me work this out,” Taras said. “The page says ‘Where to deliver’. What did I actually calculate? Where bread prices rose and by how much between 2021 and 2025. That’s my title. And I’ll ask Marta Petrivna who collected today’s requests and stock figures.”

Taras turned in the doorway.

“Half past six tomorrow?”

“It’s my day off.”

“Oh. Well, then …”

“Taras, just once, let’s have coffee when it’s light out.”

He smiled.

“Eleven?”

Solomiia nodded.

“Here in the kitchen?” she asked.

Taras glanced at Anna, who had suddenly taken a great interest in the water level in the kettle.

“Here,” he said. At the door he added, a little more quietly, “For now.”

When Taras left, Anna asked a question.

“You knew what to tell him straight away. What were you waiting for?”

“I wanted to hear what he’d ask himself.”

You’ve just seen **Socratic maieutics** in practice. Solomiia invited Taras to imagine a different situation and test whether his conclusion still held. Keep the question he came up with for your own work. “What did I actually calculate?”

**Your turn.** Taras says that with prices for 21 of 24 regions, the conclusion is almost certainly right for the whole country. What two questions would you ask him? Which part of your own answer would you reconsider depending on what you hear?

---

On Monday Marta Petrivna found the cooking oil herself. She didn’t even call. She just sent a screenshot and a thumbs-up.

“Anna,” Solomiia called from the kitchen. “I’ve put the kettle on.”

“Coming.”

“Bring your phone.”

## Documentation { #docs }

- [Streamlit: Main concepts](https://docs.streamlit.io/get-started/fundamentals/main-concepts): the "Data flow" section, why the file runs from top to bottom on every action.
- [Caching overview](https://docs.streamlit.io/develop/concepts/architecture/caching): the difference between `st.cache_data` and `st.cache_resource`, `ttl`, copies of the result.
- [Session State](https://docs.streamlit.io/develop/concepts/architecture/session-state): `key`, the `on_click`/`on_change` callbacks and the order in which they run.
- [`st.metric`](https://docs.streamlit.io/develop/api-reference/data/st.metric): `delta`, `delta_color="inverse"`, `border`.
- [Pages and navigation](https://docs.streamlit.io/develop/concepts/multipage-apps/page-and-navigation): `st.Page`, `st.navigation`, page addresses.
- [App testing](https://docs.streamlit.io/develop/api-reference/app-testing): `AppTest`, how to "press" a widget in a test and check the result.
