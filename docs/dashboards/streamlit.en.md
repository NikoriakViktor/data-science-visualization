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

In these lessons we start from an empty folder, build the dashboard "Bread by region" on the book's data (`data/wfp_food_prices_ukr.csv`) and take it all the way to deployment. The first nine steps each have a separate runnable file in the [`streamlit-bread-dashboard`](https://github.com/NikoriakViktor/streamlit-bread-dashboard) repository: run it, look at what changed, and only then read the explanation.

<!-- en-only -->
!!! info "The app speaks Ukrainian"
    The dashboard is a real app with a Ukrainian interface, so the code in this chapter keeps its Ukrainian labels and messages: the screenshots and the tests depend on them. The words you will see most often:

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

## Lessons in this chapter

- [1. Streamlit in 13 lessons. Run your first app](#step-1)
- <span id="step-2"></span>[2. Why Streamlit reruns your script](streamlit_02_rerun.md)
- <span id="step-3"></span>[3. How st.cache_data works in Streamlit](streamlit_03_cache.md)
- <span id="step-4"></span>[4. Streamlit sidebar filters](streamlit_04_filters.md)
- <span id="step-5"></span><span id="one-minute"></span>[5. Streamlit KPI cards and price changes with st.metric](streamlit_05_kpi.md)
- <span id="step-6"></span>[6. Plotly charts in Streamlit](streamlit_06_charts.md)
- <span id="step-7"></span>[7. Streamlit tables and CSV downloads](streamlit_07_csv.md)
- <span id="step-8"></span>[8. Streamlit layouts with tabs and columns](streamlit_08_layout.md)
- <span id="step-9"></span>[9. Reset Streamlit filters with st.session_state](streamlit_09_state.md)
- <span id="step-10"></span>[10. Build a multipage Streamlit app](streamlit_10_pages.md)
- <span id="step-11"></span>[11. Set a Streamlit theme in config.toml](streamlit_11_theme.md)
- <span id="step-12"></span>[12. Test Streamlit with pytest and AppTest](streamlit_12_tests.md)
- <span id="step-13"></span><span id="performance"></span><span id="troubleshooting"></span><span id="next"></span><span id="check"></span><span id="practice"></span><span id="socratic-dialogue"></span><span id="docs"></span>[13. Deploy Streamlit with Community Cloud and Docker](streamlit_13_deploy.md)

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

---

**Try it yourself.** Run the Bread by Region dashboard. Change the title and find the line of Python that controls the text in the browser.

[2. Why Streamlit reruns your script](streamlit_02_rerun.md) →
