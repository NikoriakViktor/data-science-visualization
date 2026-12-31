# Plotly Dash Tutorial: a Python Dashboard in 12 Steps

**In short.** A Dash dashboard has two parts: `app.layout` describes what is on the page, and functions with `@app.callback` change it after the user's actions. A Plotly chart goes into `dcc.Graph`. Here are 12 steps from the first application to several pages, tests and deployment.

“I clicked Chernivtsi,” Marta Petrivna said.

“What happened?”

“Nothing. That’s why I’m calling.”

Solomiia opened the chat. Below yesterday’s Streamlit screenshot Anna had sent a mock-up of the map. Marta Petrivna had been tapping the mock-up.

“I’d like to open a map and check bread prices myself. And if I picked milk on the previous page, I’d like it to stay milk.”

Anna wrote down three questions. **What’s on screen? What should change? What should stay the same?** The first leads to the `layout`, the second to a `callback`, the third to state shared across pages.

If `app.py` is running, try the [map of Ukraine](dash_10_pages.md#leaflet). On a first pass, start with the [layout](dash_02_layout.md#step-2), then trace [one invocation](dash_05_callback.md#callback-trace) and [a button click](dash_06_state.md#callback-state). To publish the app, see [free hosting on Render](dash_12_deploy.md#render-free).

<!-- en-only -->
!!! info "The app speaks Ukrainian"
    The dashboard is a real project with a Ukrainian interface, so the code in this chapter keeps its Ukrainian labels, chart titles and messages: the screenshots and the tests depend on them. The words you will see most often:

    | In the app | Meaning |
    |---|---|
    | `Хлібний кошик` | Bread Basket (the fund) |
    | `Товар` | Product |
    | `Одиниця` | Unit |
    | `Роки` | Years |
    | `Показати` | Show |
    | `Огляд` · `Ціни і курс` | Overview · Prices and exchange rate |
    | `Динаміка цін` · `Ринки зараз` | Price trend · Markets now |
    | `медіана` | median |
    | `Найдорожче` | The most expensive |
    | `Хліб (борошно 1 ґатунку)` | Bread (first grade flour) |
    | `Цукор` · `Молоко` · `Олія соняшникова` | Sugar · Milk · Sunflower oil |
    | `грн` | hryvnia (UAH) |

<!-- /en-only -->
Here is what you will get at the end (the `Огляд` ("Overview") page after choosing milk in litres):

![The final dashboard: the product menu "Молоко", unit L, four KPI cards, the "Динаміка цін" tab with grey market lines and an orange median](img/dash_final_milk.png)

!!! note "The code of this chapter"
    All files are in [`projects/dash_bread/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread). **The first nine steps each have a separate runnable file** (`step_01_hello.py` … `step_09_tabs_store.py`); the final app is `app.py` with the `pages/` folder. The code in this chapter comes from exactly these files: run a step, look at the result, then read the explanation.

The theory, how Dash works inside, why callbacks should be small, what a dependency graph is, is covered in the reference page ["Dash architecture"](../reference/dash_architecture.md). The big finished app of the book with eight tabs is in the section ["The Dash app"](../intro_pandas.md#architecture). Here we practise: what to write, in what order and how to check that it works.

| Step | File | What we add | What appears on the screen |
|---|---|---|---|
| 1 | `step_01_hello.py` | `Dash()`, `app.run(debug=True)` | a title in the browser |
| 2 | `step_02_layout.py` | a layout from `html` and `dcc` | a product menu and an empty chart |
| 3 | `step_03_data.py`, `data.py` | data: find `data/`, read once | a menu of 33 products, a data summary |
| 4 | `step_04_figure.py`, `figures.py` | Plotly Express in `dcc.Graph`, figure settings | a chart "before" and "after" |
| 5 | `step_05_callback.py` | the first callback | the chart changes from the menu |
| 6 | `step_06_state.py` | several inputs, `State`, a button, `PreventUpdate` | years and a "Show" button |
| 7 | `step_07_chain.py` | a chain of callbacks | the unit menu depends on the product |
| 8 | `step_08_kpi.py`, `components.py`, `assets/style.css` | KPI cards, styles | four numbers above the chart |
| 9 | `step_09_tabs_store.py` | `dcc.Tabs`, `dcc.Store` | the tabs "Trend" and "Markets" |
| 10 | `app.py`, `pages/` | several pages (`use_pages=True`) | the menu "Overview" / "Prices and exchange rate" / "Map of Ukraine" |
| 11 | `tests/` | callback tests and a `dash_duo` browser test | `pytest` is green |
| 12 | `requirements.txt`, `Dockerfile` | deployment: gunicorn, Render, Docker | the app at an internet address |

## Lessons in this chapter

- [1. Dash and Plotly in 12 lessons. Your first app](#step-1)
- <span id="step-2"></span><span id="layout-tree"></span>[2. Dash layout and the component tree](dash_02_layout.md)
- <span id="step-3"></span>[3. Loading CSV data in Dash](dash_03_data.md)
- <span id="step-4"></span>[4. Display a Plotly figure in Dash with dcc.Graph](dash_04_graph.md)
- <span id="step-5"></span><span id="callback-trace"></span>[5. Your first Dash callback with Input and Output](dash_05_callback.md)
- <span id="step-6"></span><span id="callback-state"></span>[6. Dash State and Input. Update on a button click](dash_06_state.md)
- <span id="step-7"></span>[7. Chained callbacks and dependent filters in Dash](dash_07_chain.md)
- <span id="step-8"></span>[8. Dash KPI cards and CSS](dash_08_kpi.md)
- <span id="step-9"></span>[9. Dash tabs and shared data with dcc.Store](dash_09_store.md)
- <span id="step-10"></span><span id="leaflet"></span>[10. Dash Pages and a map of Ukraine with Dash Leaflet](dash_10_pages.md)
- <span id="step-11"></span>[11. Testing Dash data, callbacks and the interface](dash_11_tests.md)
- <span id="step-12"></span><span id="render-free"></span><span id="problems"></span><span id="check"></span><span id="practice"></span><span id="socratic-map"></span><span id="docs"></span>[12. Deploy Dash on Render and run it in Docker](dash_12_deploy.md)

## How the app works { #architecture }

Before writing code, let us look at the finished architecture: we reach it in 10 steps. The main idea: **the Dash code is thin**. Reading the CSV and all the pandas work is in `data.py`, drawing is in `figures.py`, and callbacks only take the user's choice, call these functions and return the result.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    CSV[("data/wfp_food_prices_ukr.csv<br>data/exchange-rates_ukr.csv")] --> DATA["data.py · lru_cache<br>load_prices, load_rates"]
    DATA --> FIG["figures.py<br>trend · market_bar · rate"]
    DATA --> COMP["components.py<br>KPI cards"]
    APP["app.py · Dash(use_pages=True)<br>server = app.server"] --> STORE["dcc.Store selection<br>product, unit, years"]
    APP --> HOME["pages/home.py Overview<br>filters, KPIs, tabs"]
    APP --> KURS["pages/kurs.py Prices and rate"]
    APP --> MAP["pages/markets.py · Dash Leaflet"]
    STORE --> MAP
    HOME -- "save_selection<br>writes" --> STORE
    STORE -- "read by<br>update_kpis, update_graph" --> HOME
    STORE -- "read by<br>update_rate" --> KURS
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

| File | Responsible for | Imports dash? |
|---|---|---|
| `data.py` | find `data/`, read the CSV once, pandas filters and aggregates | no |
| `figures.py` | Plotly figures in SWD style | no (only `plotly`) |
| `components.py` | KPI cards made of `html.Div` | yes, only `html` |
| `pages/home.py`, `pages/kurs.py`, `pages/markets.py` | the page layout and callbacks | yes |
| `app.py` | create `Dash`, the shared layout, `server` for gunicorn | yes |

You can call the first two rows of this table from a notebook or a test without any server, and that is why the tests in step 11 are so simple.

## Preparation: environment and structure { #setup }

You need Python 3.11 or newer (pandas 3 does not support older versions). Clone the book repository: it has both the code and the data.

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

    If PowerShell does not let you run `Activate.ps1` ("running scripts is disabled"), run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or activate the environment from `cmd`: `.venv\Scripts\activate.bat`.

`requirements.txt` holds the versions with which all the code of this chapter was checked:

```text title="projects/dash_bread/requirements.txt"
# Dashboard dependencies. The versions the code was checked with.
dash==4.5.2
plotly==7.2.0
pandas==3.1.2
gunicorn==27.0.1   # server for deployment (Linux/macOS)
dash-leaflet==1.1.3
```

Check that you really have Dash 4:

```bash
python -c "import dash, plotly, pandas; print(dash.__version__, plotly.__version__, pandas.__version__)"
```

```text
4.5.2 7.2.0 3.1.2
```

The project structure at the end:

```text
data-science-visualization/
├── data/                         ← the book's CSV files; the app finds them itself
│   ├── wfp_food_prices_ukr.csv
│   └── exchange-rates_ukr.csv
└── projects/dash_bread/
    ├── step_01_hello.py … step_09_tabs_store.py   ← the steps of this chapter
    ├── app.py                    ← the final app
    ├── pages/
    │   ├── home.py               ← the "Overview" page
    │   ├── kurs.py               ← the "Prices and rate" page
    │   └── markets.py            ← Dash Leaflet
    ├── ukraine.geojson
    ├── render.yaml
    ├── data.py                   ← data (no Dash)
    ├── figures.py                ← Plotly figures
    ├── components.py             ← KPI cards
    ├── assets/style.css          ← styles, Dash loads them itself
    ├── tests/                    ← pytest
    ├── requirements.txt
    └── Dockerfile
```

## Step 1. The first app { #step-1 }

Anna asks herself: "What is the least that must appear in the browser so that I know Dash and the environment work?" The answer: one title.

The smallest Dash app is three lines: create `Dash`, put something into `app.layout` and start the server. `Dash(__name__)` is a Flask server plus a React page in the browser; `__name__` tells Dash where to look for the `assets/` folder (step 8).

```python title="step_01_hello.py"
"""Step 1. The smallest Dash app: one title in the browser."""
from dash import Dash, html

app = Dash(__name__)
app.layout = html.H1("Хлібний кошик: ціни на хліб")

if __name__ == "__main__":
    app.run(debug=True)  # → http://127.0.0.1:8050
```

(The title says "Bread Basket: bread prices".)

Run it:

```bash
python step_01_hello.py
```

```text
Dash is running on http://127.0.0.1:8050/

 * Serving Flask app 'step_01_hello'
 * Debug mode: on
```

Open http://127.0.0.1:8050: the title is in the browser. `debug=True` turns on two things: **hot reload** (you save the file and the page updates by itself) and an **error panel** in the bottom right corner of the browser. To stop the server, press `Ctrl+C` in the terminal.

![Step 1: the browser shows only the title "Хлібний кошик: ціни на хліб"](img/dash_step_01_hello.png)

!!! warning "Typical mistake: `run_server`"
    Old tutorials start the server with `app.run_server(debug=True)`. Dash 4 no longer has this method:

    ```text
    dash.exceptions.ObsoleteAttributeException: app.run_server has been replaced by app.run
    ```

    Write `app.run(...)`. The parameters are the same: `debug`, `port`, `host`.

---

**Try it yourself.** Run the Bread Basket dashboard locally. Check what Marta sees after you stop the server and refresh the browser.

[2. Dash layout and the component tree](dash_02_layout.md) →
