# Plotly Dash Tutorial: a Python Dashboard in 12 Steps

**In short.** A Dash dashboard has two parts: `app.layout` describes what is on the page, and functions with `@app.callback` change it after the user's actions. A Plotly chart goes into `dcc.Graph`. Here are 12 steps from the first application to several pages, tests and deployment.

“I clicked Chernivtsi,” Marta Petrivna said.

“What happened?”

“Nothing. That’s why I’m calling.”

Solomiia opened the chat. Below yesterday’s Streamlit screenshot Anna had sent a mock-up of the map. Marta Petrivna had been tapping the mock-up.

“I’d like to open a map and check bread prices myself. And if I picked milk on the previous page, I’d like it to stay milk.”

Anna wrote down three questions. **What’s on screen? What should change? What should stay the same?** The first leads to the `layout`, the second to a `callback`, the third to state shared across pages.

If `app.py` is running, try the [map of Ukraine](#leaflet). On a first pass, start with the [layout](#step-2), then trace [one invocation](#callback-trace) and [a button click](#callback-state). To publish the app, see [free hosting on Render](#render-free).

<!-- en-only -->
!!! info "The app speaks Ukrainian"
    The dashboard is a real project with a Ukrainian interface, so the code on this page keeps its Ukrainian labels, chart titles and messages: the screenshots and the tests depend on them. The words you will see most often:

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
    All files are in [`projects/dash_bread/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread). **Each step is a separate working file** (`step_01_hello.py` … `step_09_tabs_store.py`); the final app is `app.py` with the `pages/` folder. The code on this page comes from exactly these files: run a step, look at the result, then read the explanation.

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

`requirements.txt` holds the versions with which all the code of this page was checked:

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
    ├── step_01_hello.py … step_09_tabs_store.py   ← the steps of this page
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

## Step 2. Layout: a tree of components { #step-2 }

Anna's next question: "How will a callback later find exactly this menu and exactly this chart if there are several on the page?"

`app.layout` is a **tree** of Python objects. The `html` module gives ordinary HTML tags (`html.Div`, `html.H1`, `html.P`, `html.Label`), the `dcc` module (Dash Core Components) gives interactive elements: menus, sliders, charts. Nesting is set by `children`: the first argument of `html.Div([...])` is its `children`.

Every component that a callback will work with later gets an **`id`**: by it Dash finds what to read and where to write.

```python title="step_02_layout.py"
"""Step 2. A layout is a tree of components: html.* for markup, dcc.* for interaction."""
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
    dcc.Graph(id="trend"),  # empty for now: we add the chart in step 4
])

if __name__ == "__main__":
    app.run(debug=True)
```

The paragraph says: "Marta Petrivna wants to see how the price of bread changed and where it is the most expensive." The menu options are bread made of first grade flour, rye bread and sugar.

```bash
python step_02_layout.py
```

![Step 2: the title, a sentence about Marta Petrivna, the "Товар" menu and an empty chart grid](img/dash_step_02_layout.png)

The menu already opens but does nothing: there is no link between the menu and the chart yet. The empty axes are a `dcc.Graph` without `figure`.

In `dcc.Dropdown` an option is a dictionary `{"label": ..., "value": ...}`: the user sees `label`, Python gets `value`. So Marta Petrivna reads `Хліб житній` ("Rye bread"), and the code works with `Bread (rye)`, as in the data. The full list of components is in the reference page, [section "Layout (the interface)"](../reference/dash_architecture.md#3-layout-the-interface).

### Reading the tree from the leaves up { #layout-tree }

“Show me where it says ‘Sugar’.”

“In `options`. Why can’t I see it on the page?”

“Open the menu. Now close it. Which property decides what stays visible?”

Think of a component as an object with properties. Take a pencil to `step_02_layout.py`.

| Expression | What Python does | What reaches the browser |
|---|---|---|
| `html.Div([...])` | builds the parent | a container with five children in list order |
| `html.Label(..., htmlFor="commodity")` | associates a label with the field | a field label. The association itself does not invoke Python |
| `options` | supplies the available pairs | the user reads `label`, the program receives `value` |
| `value="Bread (first grade flour)"` | sets the initial selection | the menu starts on the Ukrainian label for bread |
| `dcc.Graph(id="trend")` | reserves a place for the figure | an empty plot until `figure` is supplied |

One `html.Div` contains the heading, paragraph, label, menu and graph. Wrap the label and menu in another `html.Div`. The outer container now has four direct children. The inner one has two. The callback still addresses the menu as `commodity.value`.

**Try it.** In a copy of step 2, change only the sugar option’s `label` to “White sugar”. Then set the dropdown’s own `value="Sugar"`. The first edit renames the option, the second selects it. The graph stays empty. Being siblings in `children` creates no data dependency.

In the [Layout documentation](https://dash.plotly.com/layout), look at `children` and `style`. Nesting defines structure. `className` assigns a CSS class and `style={"display": "flex", "gap": "12px"}` styles that container. Many elements can share a class. Our string IDs must be unique in the active layout.

In step 2, `app.layout = html.Div(...)` builds the tree at module import. To prepare fresh content when the page loads, you can assign `app.layout = make_layout`. Dash then calls the function to obtain the tree, including during layout validation. Parentheses in `make_layout()` would call it immediately. Reacting to slider changes is a separate callback task.

## Step 3. Data: read it once { #step-3 }

Taras asks: "Will you read the CSV every time Marta Petrivna clicks the menu? And if the file becomes ten times bigger?"

Now the real data. Two rules that will save you many hours:

1. **The path to the data does not depend on where the script was started from.** `pd.read_csv("data/...")` looks for the file relative to the current terminal folder: start it from another folder and everything fails. `find_data_dir()` walks up from the `data.py` file itself until it finds `data/wfp_food_prices_ukr.csv`, just like the book's notebooks.
2. **The CSV is read once**, not in every callback. `@lru_cache(maxsize=1)` remembers the result of the first call: all later `load_prices()` calls return the same DataFrame from memory.

```python title="data.py: finding the folder and loading"
"""The data layer of the dashboard: find data/, read the CSV once and return ready tables.

There is not a single dash import here: these functions can be called from a notebook,
from tests and from callbacks in the same way.
"""
from functools import lru_cache
from pathlib import Path

import pandas as pd

PRICES_FILE = "wfp_food_prices_ukr.csv"
RATES_FILE = "exchange-rates_ukr.csv"

# ... NAMES_UA, UNITS_UA, DEFAULT_COMMODITY, DEFAULT_UNIT


def find_data_dir(start: Path | None = None) -> Path:
    """Walks up from this file until it finds the data/ folder with the WFP prices."""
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
    """WFP prices: regional markets only (no National Average) and food only."""
    df = pd.read_csv(
        find_data_dir() / PRICES_FILE,
        usecols=["date", "admin1", "market", "latitude", "longitude", "category", "commodity", "unit", "price"],
        parse_dates=["date"],
    )
    df = df[df["admin1"].notna() & (df["category"] != "non-food")]
    return df.reset_index(drop=True)
```

The error message says: "data/… was not found next to … or above it. Run the app from a clone of the book repository."

Right after reading we drop the extras: `usecols` takes only the 7 columns we need, `admin1.notna()` keeps only regional markets (the "National Average" rows end in 2017, see the [section “‘National Average’ after 2017”](../intro_pandas.md#national-average-after-2017)), and `category != "non-food"` removes medicines, fuel and transport.

The menu needs two more small functions: a Ukrainian name for every product and a list of products for `dcc.Dropdown`.

```python title="data.py: menu options"
def label(commodity: str) -> str:
    return NAMES_UA.get(commodity, commodity)


def commodity_options() -> list[dict]:
    """Options for dcc.Dropdown: the Ukrainian name on screen, the English one in value."""
    names = sorted(load_prices()["commodity"].unique(), key=label)
    return [{"label": label(name), "value": name} for name in names]
```

Step 3 takes the data from `data.py` and fills the menu from the data, not by hand:

```python title="step_03_data.py"
"""Step 3. Data: read the CSV once at startup and fill the menu from the data."""
from dash import Dash, dcc, html

import data

prices = data.load_prices()            # ~40 ms once; after that from the lru_cache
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

The paragraph under the title says: "The data has N prices for M foods from K markets, years–years."

![Step 3: "У даних 85 623 цін на 33 продукти з 27 ринків 2014–2026" (85,623 prices for 33 products from 27 markets), the "Товар" menu and an empty chart](img/dash_step_03_data.png)

🤔 **Predict first:** the first `load_prices()` reads the CSV from disk. How many times faster will the second call be, when `lru_cache` works?

1. About twice: the data still has to be copied.
2. A hundred times.
3. Tens of thousands of times.

How much does it cost? Measurements on the same computer (three runs):

| Operation | Time |
|---|---|
| `import pandas` | 0.26–0.28 s |
| the first `load_prices()`: reading the CSV | 37–43 ms |
| a repeated `load_prices()`: from the cache | 1.2–1.7 µs |
| `select_prices("Sugar", "KG", [2014, 2026])`: a filter | 2.7–2.9 ms |

A filter in memory is about 14 times faster than reading the file. With a file of tens of megabytes the difference is seconds on every click.

??? success "Check yourself"

    Option 3. 37–43 ms against 1.2–1.7 µs is about ×25,000. `lru_cache` copies and reads nothing: it returns a reference to the same DataFrame that is already in memory. Hence the speed, and the trap in the block below. A repeated measurement on 20.12.2026 gave the same orders of magnitude: 39–54 ms for reading, 1.6–1.9 µs for a repeated call.

!!! warning "`lru_cache` returns the same object"
    All calls of `load_prices()` get **one and the same** DataFrame. If a callback does `df["price"] = ...` or `df.drop(..., inplace=True)`, it spoils the data for all later requests and all users. In callbacks only filter and compute new tables (`df[mask]`, `groupby`, `assign`): they create copies. More about this in the reference page, ["Data flow in Dash"](../reference/dash_architecture.md#7-data-flow-in-dash).

## Step 4. A Plotly chart in `dcc.Graph` { #step-4 }

`dcc.Graph` shows a Plotly figure, an object of `plotly.graph_objects.Figure`. The fastest way to get one is **Plotly Express** (`px.line`, `px.bar`): one function, and you have a ready chart with hover and zoom. But the chart "out of the box" is exploratory: a blue line on a grey background, axis labels `date` and `price`, a descriptive title. For Marta Petrivna it must be turned into an explanatory one, by the same [SWD principles](../intro_pandas.md#swd) as in notebook 2.

First, two functions of `data.py` on which the whole dashboard stands: the prices of one product in one unit, and the median across markets for every date. The median, not the mean: one market with a strange price (in step 5 we will see one for sugar in 2022) hardly moves it.

**The naive attempt.** At first Anna computed the mean, because it is the first thing that comes to mind. Taras, who collects these prices himself, asks: "And if one market sends a strange price, will your mean notice it?" Anna checks on sugar in April 2022:

```python
sugar = data.select_prices("Sugar", "KG")
april = sugar[sugar["date"] == "2022-04-15"]["price"]
print(f"ринків: {len(april)}, середнє: {april.mean():.2f}, медіана: {april.median():.2f}, максимум: {april.max():.2f}")
```

(The output labels are: markets, mean, median, maximum.)

```text
ринків: 21, середнє: 29.50, медіана: 27.74, максимум: 64.69
```

One market (Kherson, 64.69 UAH/kg) raised the mean by 1.76 UAH, that is by 6%, and on the chart this would look like sugar getting more expensive across the whole country. The median stayed where the prices of the other 20 markets are.

```python title="data.py: selection and median"
def select_prices(commodity: str, unit: str, years: list[int] | None = None) -> pd.DataFrame:
    """Prices of one product in one unit across all markets: date, market, price."""
    df = load_prices()
    mask = (df["commodity"] == commodity) & (df["unit"] == unit)
    if years:
        mask &= df["date"].dt.year.between(years[0], years[1])
    return df.loc[mask, ["date", "market", "price"]].sort_values(["date", "market"])


def median_by_month(prices: pd.DataFrame) -> pd.DataFrame:
    """The median across markets for each date: resistant to one "strange" market."""
    return prices.groupby("date", as_index=False)["price"].median()
```

Now the figure itself. Every line of the settings is a separate decision:

```python title="figures.py: the trend chart"
"""Plotly figures for the dashboard. SWD style: grey context, one accent colour, a conclusion title."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

import data

ACCENT = "#eb6834"   # the same orange as in notebook 2
ACCENT_TEXT = "#b84a1c"  # a darker shade for text: contrast with white ≥ 4.5 : 1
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
    """Grey market lines + an orange median; the title is computed from the data."""
    if prices.empty:
        return empty_figure("Немає цін для цього вибору")
    median = data.median_by_month(prices)
    first, last = median.iloc[0], median.iloc[-1]
    ratio = last["price"] / first["price"]
    name, u = data.label(commodity), data.unit_label(unit)
    title = (f"{name}: медіана {last['price']:.2f} грн/{u} — "
             f"у {ratio:.1f} раза більше, ніж у {first['date']:%m.%Y}")

    # render_mode="svg": otherwise, above 1000 rows px draws a WebGL layer ON TOP of the median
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

The texts here: `Немає цін для цього вибору` = "No prices for this choice"; the title template reads "Name: median X UAH/unit, N times more than in MM.YYYY".

| Setting | What it gives |
|---|---|
| `line_group="market"`, `color_discrete_sequence=[GREY]` | 22–27 thin grey lines: the context, the markets, not the main story |
| `fig.add_scatter(...)` with `ACCENT` | one orange median line: where to look |
| `hovertemplate=...<extra></extra>` | a tooltip "Kharkiv / 08.2026: 56.07 UAH" without an extra block with the trace name |
| `add_annotation` | a label right at the end of the line instead of a legend |
| `template="simple_white"`, `showlegend=False` | no grey background and grid |
| `title` from an f-string | a conclusion title computed from the data, which will not lie when the data is updated |

🤔 **Predict first:** in `trend_figure` the grey market lines are drawn by `px.line`, and the orange median is added by `fig.add_scatter` **after** them. Where will the median be on the sugar chart (3,295 rows)?

1. On top: what is added later is drawn above.
2. Under the grey lines.
3. It depends on how many rows the table has.

Step 4 shows both figures side by side, "before" and "after":

```python title="step_04_figure.py"
"""Step 4. The first Plotly Express chart in dcc.Graph: first "as is", then tuned."""
import plotly.express as px
from dash import Dash, dcc, html

import data
import figures

prices = data.select_prices(data.DEFAULT_COMMODITY, data.DEFAULT_UNIT)


def plain_figure(prices):
    """A chart "out of the box": one median line, the standard template and a descriptive title."""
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

The two headings mean "Before: default settings" and "After: grey context, one accent, conclusion title".

![Step 4: at the top the standard Plotly Express (blue line, grey background, labels date and price), at the bottom grey market lines, an orange median and the title "Хліб (борошно 1 ґатунку): медіана 55.82 грн/кг — у 3.2 раза більше, ніж у 12.2018" (median 55.82 UAH/kg, 3.2 times more than in 12.2018)](img/dash_step_04_figure.png)

The first answer for Marta Petrivna is already here: **bread made of first grade flour became 3.2 times more expensive in less than 8 years, from 17.52 to 55.82 UAH/kg (median across markets, August 2026)**.

!!! warning "Typical mistake: the accent line hides under the grey ones"
    Plotly Express decides by itself what to draw with: if the table has more than 1,000 rows, `px.line` creates a `scattergl` trace (WebGL), not `scatter` (SVG). The browser puts the WebGL layer **on top of** SVG, and the orange median added with `add_scatter` ends up under the grey lines, although it was added last. A check on sugar (3,295 rows):

    ```python
    import plotly.express as px
    print(px.line(prices, x="date", y="price", line_group="market").data[0].type)
    ```

    ```text
    scattergl
    ```

    This is how the sugar chart looked before the fix: the median is barely visible.

    ![A sugar chart where the orange median is hidden under the grey market lines](img/dash_problem_webgl.png)

    The fix is `render_mode="svg"` in `px.line`: all traces become SVG, and the drawing order again follows the order of adding. For 27 lines of 150 points SVG works without lag; you need WebGL at tens of thousands of points.

??? success "Check yourself"

    Options 2 and 3 are right together: without `render_mode="svg"` on more than 1,000 rows `px.line` creates a `scattergl` trace, and the WebGL layer lies on top of SVG, so the median ends up under the grey lines. On a small table the trace would be `scatter`, and the median would be on top. Even bread, the default (2,142 rows), falls into `scattergl`, so `render_mode="svg"` is always in `trend_figure`.

More about figure settings: [Plotly: Styling Plotly Express](https://plotly.com/python/styling-plotly-express/), [hover text](https://plotly.com/python/hover-text-and-formatting/), [text and annotations](https://plotly.com/python/text-and-annotations/).

## Step 5. The first callback { #step-5 }

If the notation `@app.callback(...)` is not obvious yet, review [decorators as an architectural tool](https://nikoriak.dev/python-fundamentals/en/03_functions/06_decorators_architecture/). Here a decorator registers dependencies between components, and a Python function computes the result.

Marta Petrivna asks: "I picked sugar, and the chart is still about bread. Won't it change by itself?" Anna puts the question more precisely: "How do I tell Dash: when *this* menu changes, recalculate *that* chart?"

A **callback** is a function that Dash calls when a property of a component changes. The decorator describes the link: `Input("commodity", "value")` means listen to the `value` property of the `commodity` menu, `Output("trend", "figure")` means put the function result into the `figure` property of the `trend` chart. The `Input` values arrive in the function **as arguments in the same order** as in the decorator.

```python title="step_05_callback.py"
"""Step 5. The first callback: choose a product in the menu → the chart is redrawn."""
from dash import Dash, Input, Output, dcc, html

import data
import figures

data.load_prices()  # warm up the cache before the first request

app = Dash(__name__)

app.layout = html.Div([
    html.H1("Хлібний кошик: ціни на хліб"),
    html.Label("Товар", htmlFor="commodity"),
    dcc.Dropdown(id="commodity", options=data.commodity_options(),
                 value=data.DEFAULT_COMMODITY, clearable=False),
    dcc.Graph(id="trend"),
])


@app.callback(
    Output("trend", "figure"),      # where to put the result: the figure property of the trend component
    Input("commodity", "value"),    # what to listen to: the value property of the commodity menu
)
def update_trend(commodity):
    unit = data.units_for(commodity)[0]   # for now take the first unit; units come in step 7
    prices = data.select_prices(commodity, unit)
    return figures.trend_figure(prices, commodity, unit)


if __name__ == "__main__":
    app.run(debug=True)
```

🤔 **Predict first:** in the layout `dcc.Graph(id="trend")` is created without `figure`. What will Marta Petrivna see right after opening the page, before choosing anything?

1. Empty axes, as in step 2: the callback waits for the menu to change.
2. The bread chart.

At startup Dash calls every callback once with the initial values, so the chart appears at once, without a click.

??? success "Check yourself"

    Option 2. We opened the page in a browser (Playwright, headless Chromium) and counted the requests to `/_dash-update-component`: right after loading there is exactly one, for `trend.figure`, without any changed input. This is the initial call `update_trend("Bread (first grade flour)")`. After choosing sugar there is one more request, now with a changed `commodity.value`.

Choose `Цукор` (sugar):

![Step 5: "Цукор" chosen in the menu, the title "Цукор: медіана 30.52 грн/кг — у 3.5 раза більше, ніж у 03.2014"; on the grey background one market with a peak above 60 UAH in 2022](img/dash_step_05_callback.png)

What happens between the click and the new chart:

```mermaid
sequenceDiagram
    participant U as Marta Petrivna
    participant B as browser (React)
    participant S as Dash server (Flask)
    participant F as update_trend
    participant D as data.py, figures.py
    U->>B: chooses "Sugar" in the menu
    B->>S: POST /_dash-update-component<br>commodity.value = "Sugar"
    S->>F: update_trend("Sugar")
    F->>D: units_for, select_prices,<br>trend_figure
    D-->>F: Figure (data from the cache, ~3 ms filter)
    F-->>S: return fig
    S-->>B: figure JSON
    B-->>U: Plotly.js redraws the chart
```

The browser does not reload the page: it sends only the **changed value** to the server and gets back only the **new property** `figure`. Python works only on the server; in the browser there are React and Plotly.js. The full request cycle is in the reference page, ["The full cycle of network interaction"](../reference/dash_architecture.md#the-full-cycle-of-network-interaction).

!!! warning "Typical mistake: an id with a typo"
    A callback listens to a component that is not in the layout, for example `Input("comodity", "value")` instead of `"commodity"`. Python does not fail: the server starts, and the browser error panel (`debug=True`) shows:

    ```text
    ID not found in layout
    Attempting to connect a callback Input item to component:
      "comodity"
    but no components with that id exist in the layout.
    ```

    Without `debug=True` the chart just silently does not update, so during development always run with `debug=True`.

### Following one selection from mouse to chart { #callback-trace }

“I know how to test this,” Solomiia said. “One `print` before the layout and another inside `render`.”

She ran `projects/dispatch/dash_app.py` from the [dispatch exercise](index.md#dispatch), waited for the first report and selected School. Only the second message appeared in the terminal.

“That’s odd. In Streamlit I saw the start of the file every time. Here the page changed without rebuilding the layout. Who passed School to my function?”

Anna covered the function body with her hand, leaving just the decorator.

“Find where it says which selection to read and where to send the answer.”

“`Input("place", "value")` reads the selection. `Output("result", "children")` puts the result in that section. So I can update the heading, numbers and call list together and leave the other menus alone.”

“We call that function a **callback**.”

Solomiia selected 10:03 and then changed the date to November 4. She checked that both the four parcels and the reminder about R4 disappeared. Trace the value of `metrics` in `render` when the log is missing. Then find the corresponding input and output for the price chart.

“Find the line where we call `update_trend("Sugar")`.”

“I see a `def`, but no call. I was about to add one at the bottom.”

Look at the component and property pairs in [Basic Callbacks](https://dash.plotly.com/basic-callbacks). Follow step 5 in two places, Python on the server and the browser tab.

1. **Registration.** Python reads the module. The decorator above `def` registers the function for `trend.figure`. Dash records its dependency on `commodity.value`. Marta hasn’t selected anything yet.
2. **Initial load.** The browser receives the tree and dependency graph. The menu already has a value. By default Dash invokes the callback with that value, so bread appears without a click.
3. **Event.** Marta picks sugar. The browser changes `commodity.value` to `"Sugar"`. The dependency identifies the server callback to request. The value travels to the server. The CSV stays there.
4. **Argument.** In our positional syntax, the first `Input` becomes the first argument. Rename the variable `commodity` to `product` throughout the function if you like. The string `"commodity"` in the decorator must still match the menu ID.
5. **Calculation.** `units_for("Sugar")[0]` yields `"KG"`. `select_prices` selects rows and `trend_figure` builds a figure. Returning just the title string would give `figure` the wrong type.
6. **Response.** Dash serialises the result. The browser sets `trend.figure` and Plotly redraws the chart. The menu stays put. `Output` specifies the destination. It is not an argument to `update_trend`.

**Experiment.** Insert `print("trend", repr(commodity), flush=True)` at the top of the function. Open the browser’s Network panel, clear it and select sugar. Find the `_dash-update-component` request. Compare `inputs` and `output` in its payload with the decorator. Locate `trend` and `figure` in the response. Now close the menu without changing its value. Did this particular function run again?

## Step 6. Several inputs, State and a button { #step-6 }

Marta Petrivna wants to look only at the "war" years. We add a `dcc.RangeSlider` with years. Anna asks herself: "If the slider becomes an `Input`, how many times will the chart be recalculated while Marta Petrivna drags the handle from 2014 to 2022?" The answer: for every intermediate year, eight recalculations instead of one. So:

- **`Input("show", "n_clicks")`** is the trigger: the callback fires only on a button press (`n_clicks` is a press counter);
- **`State("commodity", "value")`, `State("years", "value")`**: the values are read at the moment of the call, but changing them does **not** start the callback;
- **`prevent_initial_call=True`**: do not call the callback at startup (nobody has pressed the button yet), so we put the initial chart into the layout right away;
- **`raise PreventUpdate`** means "change nothing": if the menu was cleared with the cross, the chart stays as it was instead of failing with an error.

```python title="step_06_state.py"
"""Step 6. Several inputs, State and a button: compute only when the user has pressed "Show"."""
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
    # prevent_initial_call below means: the callback is not called at startup,
    # so we put the initial chart into the layout right away
    dcc.Graph(id="trend", figure=figures.trend_figure(
        data.select_prices(data.DEFAULT_COMMODITY, data.DEFAULT_UNIT),
        data.DEFAULT_COMMODITY, data.DEFAULT_UNIT)),
])


@app.callback(
    Output("trend", "figure"),
    Output("message", "children"),
    Input("show", "n_clicks"),          # trigger: the button only
    State("commodity", "value"),        # State: we read the value but do not react to changes
    State("years", "value"),
    prevent_initial_call=True,
)
def update_trend(n_clicks, commodity, years):
    if not commodity:                   # the menu was cleared with the cross → change nothing
        raise PreventUpdate
    unit = data.units_for(commodity)[0]
    prices = data.select_prices(commodity, unit, years)
    message = f"Натискань: {n_clicks}. Показано {years[0]}–{years[1]}, рядків: {len(prices)}."
    return figures.trend_figure(prices, commodity, unit), message


if __name__ == "__main__":
    app.run(debug=True)
```

The labels are `Роки` (Years) and `Показати` (Show); the message under the button says "Presses: N. Shown years, rows: M."

🤔 **Predict first:** Marta Petrivna moved the left handle to 2022 and picked `Цукор` in the menu, but has not pressed `Показати` yet. What is on the chart?

1. Sugar for 2022–2026.
2. Sugar for all years, because the menu changed.
3. Still bread for all years.

Move the left handle to 2022 and press `Показати`:

![Step 6: years 2022–2026, under the button "Натискань: 1. Показано 2022–2026, рядків: 1224." (presses: 1, rows: 1224), the title ends with "у 2.1 раза більше, ніж у 01.2022" (2.1 times more than in 01.2022)](img/dash_step_06_state.png)

??? success "Check yourself"

    Option 3. We repeated this in a browser (Playwright): opening the page, eight slider steps and choosing sugar gave **zero** requests to the server, and the chart title is still `Хліб (борошно 1 ґатунку)…`. Both filters are `State`, and `prevent_initial_call=True` also removed the call at startup. After a click on `Показати` there is one request, and the chart shows sugar for 2022–2026 (the message says 1265 rows).

The second answer: **since January 2022 bread has become 2.1 times more expensive**: more than half of all the growth since 2018 happened in the war years.

The callback has two `Output`s, and it returns a tuple of two values in the same order. `Input` and `State` can be mixed in any way, but the function arguments follow the decorator order: all `Input`s first, then all `State`s. The theory is in the reference page, ["Input / Output / State"](../reference/dash_architecture.md#input--output--state-managing-the-data-flow) and ["The early-exit pattern"](../reference/dash_architecture.md#the-early-exit-pattern-preventupdate).

!!! tip "`PreventUpdate` or `no_update`"
    `raise PreventUpdate` cancels the **whole** callback: no `Output` changes. If you need to update only some outputs, return `dash.no_update` in place of those that should stay as they were.

### Why the years changed but the chart stayed put { #callback-state }

“Taras, are you editing the filters or showing Marta the result?”

“Editing. I’ve only set the first year.”

Step 6 has two sets of values. The menu and slider hold a draft. The chart and message describe the last applied selection. Work in pairs. One person changes the page, the other predicts the arguments before the call.

| Action | Step 6 call to `update_trend` | Result |
|---|---|---|
| Open | none, `prevent_initial_call=True` | initial figure from `layout` |
| Select sugar and 2024–2026 | none, only `State` changed | previous chart |
| Click once | `update_trend(1, "Sugar", [2024, 2026])` | new figure and message |
| Clear selection and click | `update_trend(2, None, [2024, 2026])` | `PreventUpdate` preserves both previous outputs |

An `Input` supplies a value and can trigger a call. A `State` supplies its current value when the function runs. It doesn’t persist anything across pages by itself. Here the arguments follow the decorator order after the outputs. `return figure, message` fills both outputs in declaration order.

**Change the behaviour.** In a copy of step 6 add `from dash import no_update`. Replace `raise PreventUpdate` with `return no_update, "Select a product"`. The chart stays and the message changes. `None` is itself a value, so don’t use it to mean “leave untouched”. Compare the two approaches in [Advanced Callbacks](https://dash.plotly.com/advanced-callbacks).

## Step 7. A chain of callbacks { #step-7 }

“I’ll draw the chart first, then update the units,” Solomiia said.

“Marta has milk in litres on her screen. She picks bread. If you ask for a chart right now, what goes to the server?”

“Bread and… litres. Both values really were on the screen. I can’t tell whether they ever made sense **together**.”

Anna covered the chart with her hand.

“Just fill in the second menu for now. Which choice can you keep?”

“If the old unit is on the new list, I’ll keep it. Otherwise I’ll take the first available unit. Then I can send the pair to the chart.”

“Those are **dependent filters**. In Dash, connecting the output of one function to the input of the next gives us a **chain of callbacks**.”

Solomiia tried it in reverse. She switched from bread to milk. Kilograms stayed selected. As soon as she switched back to litres, the most recent years disappeared from the chart.

Marta Petrivna picks milk and wonders: "Why does the chart start in 2018? Milk was sold before too." Anna looks into the data and asks herself: "In what was milk measured before 2018?"

Milk and sour cream have prices in two units: until 2017 per litre (`L`), from 2018 per kilogram (`KG`). Mixing them in one chart is the same mistake as with bread in the [section about National Average](../intro_pandas.md#national-average-after-2017). So we add a unit menu whose options depend on the chosen product:

```python title="data.py: the units of a product"
def units_for(commodity: str) -> list[str]:
    """The units in which this product has prices (milk and sour cream have two)."""
    df = load_prices()
    return sorted(df.loc[df["commodity"] == commodity, "unit"].unique())
```

We get a **chain**: product → `update_units` → unit → `update_trend` → chart. The output of the first callback (`unit.value`) is the input of the second, and Dash itself waits until the first one finishes.

```python title="step_07_chain.py"
"""Step 7. A chain of callbacks: product → available units → chart."""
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
    dcc.Dropdown(id="unit", clearable=False),       # the callback fills options and value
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
    """Link 1: milk has both KG and L, sugar only KG."""
    units = data.units_for(commodity)
    return units, current_unit if current_unit in units else units[0]


@app.callback(
    Output("trend", "figure"),
    Input("unit", "value"),            # link 2: fires AFTER update_units
    Input("show", "n_clicks"),         # the years are applied with the button
    State("commodity", "value"),
    State("years", "value"),
)
def update_trend(unit, n_clicks, commodity, years):
    prices = data.select_prices(commodity, unit, years)
    return figures.trend_figure(prices, commodity, unit)


if __name__ == "__main__":
    app.run(debug=True)
```

🤔 **Predict first:** Marta Petrivna switches from `Цукор` (sugar) to `Рис` (rice). Both products have only one unit, `KG`, so `update_units` returns the same `unit.value = "KG"`. How many callbacks will the server run?

1. One: `update_units`; the unit did not change, so we do not touch the chart.
2. Two: `update_units`, then `update_trend`.

How the chain fires when Marta Petrivna chooses milk (the unit before was `KG`):

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph P1 ["the user changed commodity.value"]
        direction LR
        A1["commodity.value<br>= Milk"]
        A2["unit.value<br>= KG (old)"]
    end
    subgraph P2 ["update_units(Milk, KG)"]
        direction LR
        B1["units_for(Milk)<br>= [KG, L]"]
        B2{"Is KG in the list?"}
        B3["yes: keep KG<br>options = [KG, L]"]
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

(The last box shows the chart title the app prints in Ukrainian: "Milk: median 46.99 UAH/kg, 2.0 times more than in 12.2018".)

Notice: `unit.value` did not change (it was `KG` and stayed `KG`), but `update_trend` still fired. Dash starts the next link because `update_units` **wrote** `unit.value`; it does not compare the old and new values. Checked in a browser: going from sugar to rice (both only `KG`), both callbacks ran and the title changed to `Рис: медіана 52.26 грн/кг` ("Rice: median 52.26 UAH/kg").

??? success "Check yourself"

    Option 2. In a browser (Playwright) every product change gives exactly two requests to the server: first `unit.options` + `unit.value`, then `trend.figure` with the changed input `unit.value`. So it is for sugar → rice and for rice → milk. Even when the page opens there are two requests, not three: Dash sees that `update_trend` depends on the output of `update_units` and waits for it instead of calling the chart twice.

![Step 7: "Молоко" chosen, the unit menu open with the options KG and L; the milk chart in KG from 2018](img/dash_step_07_chain.png)

`State("unit", "value")` in `update_units` is needed so as not to reset the unit for no reason: you chose milk in `L`, switched to sour cream, and you stay in `L`, because it exists there too.

### With several inputs, which one changed?

In step 7 temporarily add `from dash import ctx` and print `print(ctx.triggered_id, ctx.triggered_prop_ids)` inside `update_trend`. Click the button, then switch milk from kilograms to litres. Expect `show` and `unit`. On an initial call without an event, `triggered_id` is `None`. When several properties change together, inspect all keys of `triggered_prop_ids`. Context exists during a Dash invocation, so remove the diagnostic line before calling the function directly in a test.

“I never clicked Show, but the new years took effect!”

“What did you change just before that?”

“The unit. Oh. It triggered the function, which read the years too.”

This matters in the final app too. Moving the slider alone leaves `years.value` pending. Any input to `save_selection` can commit those years. If confirmation is mandatory, make the button the only `Input` and pass all form fields as `State`.

## Step 8. KPI cards and styles { #step-8 }

Marta Petrivna looks at the lines and says: "Nice, but how much does bread cost *now*? I need a number for the meeting." Anna asks herself: "Which four numbers will Marta Petrivna read in five seconds, and can I count them from the same selection as the chart?"

Marta Petrivna needs **numbers**, not only lines: how much it costs now, how much it grew in a year, where it is the most expensive. We compute them in `data.py`, an ordinary pandas function without Dash:

```python title="data.py: KPIs"
def latest_by_market(prices: pd.DataFrame) -> pd.DataFrame:
    """Prices on the last date, from the cheapest market to the most expensive."""
    last = prices["date"].max()
    return prices[prices["date"] == last].sort_values("price")


def kpis(prices: pd.DataFrame) -> dict:
    """Four numbers for the cards: the last median, the change over a year, the most expensive market, the number of markets."""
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

`components.py` draws a card: a piece of layout returned by a function.

```python title="components.py"
"""Small repeating pieces of the interface: KPI cards."""
from dash import html

import data


def kpi_card(title: str, value: str, note: str, accent: bool = False) -> html.Div:
    return html.Div(className="kpi kpi-accent" if accent else "kpi", children=[
        html.Div(title, className="kpi-title"),
        html.Div(value, className="kpi-value"),
        html.Div(note, className="kpi-note"),
    ])


def kpi_cards(prices, unit: str) -> list:
    """Four cards from data.kpis(); if there is no data, one hint card."""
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

The card titles mean "Median across markets", "Over the year", "The most expensive" and "Markets in the data"; the empty card says "No data: change the product or the years".

One callback now has **two outputs** from the same filtered data, the chart and the cards, so the filter runs once:

```python title="step_08_kpi.py: new compared with step 7"
@app.callback(
    Output("trend", "figure"),
    Output("kpis", "children"),        # one callback, two outputs from the same data
    Input("unit", "value"),
    Input("show", "n_clicks"),
    State("commodity", "value"),
    State("years", "value"),
)
def update_dashboard(unit, n_clicks, commodity, years):
    prices = data.select_prices(commodity, unit, years)
    return figures.trend_figure(prices, commodity, unit), kpi_cards(prices, unit)
```

The full file is [`step_08_kpi.py`](https://github.com/NikoriakViktor/data-science-visualization/blob/main/projects/dash_bread/step_08_kpi.py): the layout is the same as in step 7, but every block got a `className`, and an `html.Div(id="kpis", className="kpis")` appeared above the chart.

**Styles.** Dash automatically loads all `.css` and `.js` files from the `assets/` folder next to the app, without `<link>` and without external CDNs. The classes from CSS are switched on with `className=` in the components. (The comments inside this file are in Ukrainian: the first says Dash loads all `.css` from `assets/` by itself, the second that the variables are Dash 4 colours for tabs, the slider and the menu.)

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

`--Dash-Fill-Interactive-Strong` is the CSS variable with which Dash 4 paints the active tab, the slider and the selected menu item (purple by default). We override it, and the whole interface takes the book's orange accent.

![Step 8: the filter panel in a white card, the "Показати" button, four KPIs (55.82 UAH, +19.6%, Khmelnytskiy with an orange border, 22 markets) and the trend chart](img/dash_step_08_kpi.png)

The third answer: **the most expensive bread is in Khmelnytskyi, 73.35 UAH/kg, with a median of 55.82**; over a year the median grew by 19.6%.

!!! warning "`assets/` affects all apps in the folder"
    The `assets/` folder is tied to the folder of the file that has `Dash(__name__)`, not to a particular step. So in the cloned repository the styles (light background, font) are already visible in steps 1–7: all `step_*.py` files lie next to `assets/`. If your app is in a subfolder and the styles did not load, check that `assets/` lies next to the file that creates `Dash`.

## Step 9. Tabs and `dcc.Store` { #step-9 }

Now two "pictures" of the same data: the trend over time and the markets on the last date. Instead of two charts one under another we use **tabs**, `dcc.Tabs`: the value of the active tab (`tabs.value`) is one more `Input`.

Taras asks the second question: "Do you keep the product choice in a variable? And if Marta Petrivna and I open the dashboard at the same time, and I choose oil, will she get oil too?" Who keeps the user's choice if several callbacks read it? A global Python variable will not do: the server serves many users, and they would overwrite each other's choice (see the reference page, ["Anti-patterns"](../reference/dash_architecture.md#9-anti-patterns-very-important)). For this there is **`dcc.Store`**, an invisible component that keeps JSON in each user's browser:

- `save_selection` is the **only** one that writes into `selection.data`;
- `update_kpis` and `update_graph` only read it (`Input("selection", "data")`).

```python title="step_09_tabs_store.py"
"""Step 9. dcc.Tabs and dcc.Store: the choice is saved once, several callbacks read it."""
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
    dcc.Store(id="selection", data=DEFAULT),   # shared state: what is chosen now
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
    """The only place that writes to the Store. Other callbacks only read selection."""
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

The tabs are `Динаміка цін` (Price trend) and `Ринки зараз` (Markets now).

The second tab uses a new figure, horizontal bars with one accent:

```python title="figures.py: markets on the last date"
def market_bar_figure(prices: pd.DataFrame, commodity: str, unit: str) -> go.Figure:
    """Prices on the last date by market; the most expensive in the accent colour, the rest grey."""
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

The title template reads "The most expensive: market X UAH/unit, N% above the median (date)".

🤔 **Predict first:** Marta Petrivna changes nothing in the filters and only switches the tab from `Динаміка цін` to `Ринки зараз`. How many callbacks will the server run?

1. Four, as when the page opens: units, Store, KPI, chart.
2. Two: KPI and chart.
3. One: only the chart.

Choose oil and the `Ринки зараз` tab:

![Step 9: "Олія соняшникова" (sunflower oil), L; KPIs 99.65 UAH, +23.1%, Kyiv city, 23 markets; the "Ринки зараз" tab with bars by market, the most expensive Kyiv city in orange, a dotted median line at 99.65](img/dash_step_09_tabs_store.png)

??? success "Check yourself"

    Option 3. In a browser (Playwright) opening the page gave four requests: `unit` → `selection.data` → `kpis.children` and `main-graph.figure`. Switching the tab is **one** request, `main-graph.figure` with a changed `tabs.value`. `tabs.value` is an input only of `update_graph`, and `selection.data` did not change, so the KPIs are not recalculated. Changing the product gives four requests again: the chain goes from units to the Store and on to both readers.

`dcc.Loading` around the chart shows a spinner while the callback computes. What is best to put into the `Store`: a **small choice** (product, unit, years: a few dozen bytes), not a filtered table, because the `Store` travels as JSON between browser and server on every call. More in the reference page, ["Caching with dcc.Store"](../reference/dash_architecture.md#caching-with-dccstore).

!!! warning "Typical mistake: two callbacks write to one Output"
    If you write `selection.data` from two different callbacks, the browser shows:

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

    The simplest way is as in step 9: one "writer" callback with several `Input`s, and if you need to know which one started it, `dash.ctx.triggered_id` tells you.

## Step 10. Several pages { #step-10 }

Taras's question, "is it all the exchange rate?", deserves a screen of its own. Anna asks herself: "How do I compare a price in hryvnias per kilogram and an exchange rate in hryvnias per dollar, if they have different units and scales?" Hence the idea of the index below. Dash can do several pages out of the box: `Dash(__name__, use_pages=True)` imports all modules from the `pages/` folder, and each module registers itself with `dash.register_page`. The app becomes:

```python title="app.py"
"""The final "Bread Basket" dashboard: three pages, a shared product choice in dcc.Store.

Run for development:   python app.py              → http://127.0.0.1:8050
Run as on a server:    gunicorn app:server -b 0.0.0.0:8050
"""
import os

import dash
from dash import Dash, dcc, html

import data

# The data is read once, at import time, before the first request.
data.load_prices()
data.load_rates()

app = Dash(__name__, use_pages=True, title="Хлібний кошик · ціни")
server = app.server  # the Flask app: this is what gunicorn runs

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
        # The product choice lives here, outside the pages, so it survives switching between them.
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

The title of the browser tab means "Bread Basket · prices", the header "Bread Basket: where to deliver bread", and the footer "Data: WFP via HDX, exchange rate from FAO. Regional markets, retail prices, UAH."

What matters here:

- `dash.page_container` is the place where Dash puts the layout of the current page;
- `dash.page_registry` is a dictionary of all pages; we build the `dcc.Link` menu from it (switching without a reload);
- `dcc.Store` lies in the **shared** layout, not on a page, so the product choice survives switching between pages; `storage_type="session"` also survives a reload of the browser tab;
- `server = app.server` is the Flask app for gunicorn (step 12).

The `Огляд` ("Overview") page is step 9 moved into a module. The differences: instead of `app.layout` there is a `layout` variable, instead of `@app.callback` there is `@callback` from `dash` (a page module has no `app` variable), and the product menu and the slider have `persistence=True`, so that after coming back from another page they show what Marta Petrivna chose:

```python title="pages/home.py: the beginning and the callbacks (full file in the repository)"
"""The "Overview" page: filters, KPI cards and two tabs, trend and markets."""
import dash
from dash import Input, Output, State, callback, dcc, html
from dash.exceptions import PreventUpdate

import components
import data
import figures

dash.register_page(__name__, path="/", name="Огляд", order=0)

FIRST_YEAR, LAST_YEAR = data.year_bounds()

# ... controls() and layout are as in step 9, + persistence=True on the product menu and the slider
# ... update_units, update_kpis, update_graph are as in step 9, only @callback instead of @app.callback


@callback(
    Output("selection", "data"),
    Input("unit", "value"),            # product → unit → Store: updates at once
    Input("show", "n_clicks"),         # years: with the button
    State("commodity", "value"),
    State("years", "value"),
    prevent_initial_call=True,
)
def save_selection(unit, n_clicks, commodity, years):
    if not commodity or not unit:
        raise PreventUpdate
    return {"commodity": commodity, "unit": unit, "years": years}
```

The second page is a chart of price and exchange rate. Not two axes, but an **index** (the first common month = 100) on one axis, as in the [worked example of the book](../intro_pandas.md#practice):

```python title="pages/kurs.py"
"""The "Prices and rate" page: the product chosen on "Overview" against the UAH/USD rate."""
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

The text on the page says: "Taras says: 'It is all the dollar rate!' We check: price and rate are turned into an index (first common month = 100) on one axis, without a second axis that is easy to 'tune'." The note under it says which product is shown, how many months the price and rate share, and that you change the product on the `Огляд` page.

```python title="data.py: price and rate as indexes"
@lru_cache(maxsize=1)
def load_rates() -> pd.DataFrame:
    """UAH/USD rate by month (the FAO series "Local currency units per USD")."""
    rates = pd.read_csv(
        find_data_dir() / RATES_FILE,
        usecols=["StartDate", "Element", "Months", "Value"],
        parse_dates=["StartDate"],
    )
    # the file has two FAO series and "Annual value" rows with the same StartDate as January
    rates = rates[(rates["Element"] == "Local currency units per USD")
                  & (rates["Months"] != "Annual value")]
    return rates.rename(columns={"StartDate": "date", "Value": "uah_per_usd"})[["date", "uah_per_usd"]]


def price_vs_rate(commodity: str, unit: str) -> pd.DataFrame:
    """Median price and rate for the common months, both as an index: first month = 100."""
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

(`ціна` is the column "price" and `курс` is the column "exchange rate".)

🤔 **Predict first:** who is right about bread made of first grade flour, from December 2018 to January 2026?

1. Taras: the price grew about as much as the dollar rate.
2. The price grew noticeably more than the rate.
3. The rate grew more than the price.

Run the final app:

```bash
python app.py
```

![The "Ціни і курс" page for milk in litres: the title "Ціна «Молоко» з 03.2014 зросла у 2.3 раза, курс долара — у 2.8 раза" (the price of milk grew 2.3 times since 03.2014, the dollar rate 2.8 times), a grey rate line and an orange price line](img/dash_final_kurs.png)

For bread made of first grade flour (86 common months, 12.2018 to 01.2026) the same page says: **the price grew 2.8 times, the dollar rate 1.5 times**. Bread prices rose faster. These two indices cannot tell us how much of the increase the exchange rate caused. For milk in 2014–2017 it is the opposite: the dollar grew more (2.8 times) than the price (2.3 times).

??? success "Check yourself"

    Option 2. `data.price_vs_rate("Bread (first grade flour)", "KG")` in the last common month gives a price index of 282 and a rate index of 154: price ×2.82, rate ×1.54. The indices show different rates of growth. But for milk in litres (45 months, 03.2014 to 12.2017) option 3 would be right: rate ×2.77, price ×2.33. One question gives different answers for different products, which is why the page has a menu and not one chart.

!!! warning "Typical mistake: `register_page` outside the app"
    Importing a page module before `Dash(..., use_pages=True)` is created, for example `import pages.home` in a test or a notebook, fails:

    ```text
    dash.exceptions.PageError: `dash.register_page()` must be called after app instantiation
    ```

    Dash imports the pages itself. In tests first `import app`, then `from pages import home`, as in `tests/test_callbacks.py`.

!!! warning "Typical mistake: duplicate months in the exchange rate"
    `exchange-rates_ukr.csv` has two FAO series (`Local currency units per USD` and `Standard local currency units per USD`) and yearly `Annual value` rows whose `StartDate` is 1 January, like the January row. Without filtering by `Element` and `Months`, 33 months appear in the file twice or three times (63 extra rows), and a `merge` by month blows up the table: the chart gets "saw tooth" jumps in January. We checked on bread: a naive `merge` of the median prices with the raw rate file gives **100 rows instead of 86**: 14 months of bread were silently doubled, without any error. So `load_rates()` drops both the second series and `Annual value`, and the test `test_rates_have_one_row_per_month` watches that it stays so.

### Page three. A map of Ukraine with Dash Leaflet { #leaflet }

“I’ve got twenty-two markets,” Solomiia said. “But twenty-one dots.”

“Which row did you lose?”

“That’s what I thought too. Then I clicked Kyiv.”

![Market map of Ukraine. In August 2026, 22 markets have 21 coordinate pairs.](img/dash_markets.png)

Run `python app.py` from `projects/dash_bread`. Open the [local map](http://127.0.0.1:8050/map) in a fresh session. For first-grade flour bread in August 2026, the median is **55.82 UAH/kg**. The purple point holds two WFP entries at `[50.45, 30.52]`. These are `Kyiv` at 67.53 and `Kyiv city` at 66.83 UAH/kg. Both observations contribute separately to the median.

#### Can you subtract two dots?

“Easy. I’ll take the July price at the same coordinates and subtract it from the August price.”

Anna wrote the July prices in the margin. `Kyiv`, 67.53. `Kyiv city`, 65.39.

“Which one goes with August’s 66.83?”

Solomiia had already written “−0.70”. Beside it she wrote “+1.44”.

“I was about to tell Marta bread got cheaper. Now it’s gone up. I used the right coordinates both times. **I don’t know whose price I subtracted.**”

“Fold up the map. Read me one row from the very beginning.”

“`Kyiv city`. July 65.39, August 66.83. Up 1.44 UAH/kg. And `Kyiv` was 67.53 both times. Zero change there. I’ll pair each market with its own July price before I put them on the map.”

“The market name is our **matching key** here. We’ve already picked one product and unit. In this file that leaves at most one quote per market per month.”

Taras drew three boxes in the margin. June, 50. July, blank. August, 50.

**What goes in the August Δ column?**

“A dash.” Solomiia covered June with her finger. “We have no July price. If the August price were missing, the market would be missing from the August table altogether.”

Check `with_changes`. It goes back **one calendar month** within the selected years. If the selection starts in January, the previous December is out of range. A dash alone can’t tell you whether the market missed a report.

On the overview page pick 2026 alone and first-grade flour bread. Open the map and switch to January. Now include 2025, click Show and select January 2026 again. Which dashes disappeared? The browser passes the selected years through `selection.data`. The month menu is rebuilt. When you change just the month, `show_markets` gets a new date and the same selection from `dcc.Store`. Clicking a dot opens the prices the server already sent.

#### Build the map one layer at a time

Open [pages/markets.py](https://github.com/NikoriakViktor/data-science-visualization/blob/main/projects/dash_bread/pages/markets.py) alongside the [Dash Leaflet authors’ example](https://github.com/emilhe/dash-leaflet). First run this smaller version as a separate file in `projects/dash_bread`.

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

1. `dl.Map` defines the viewport. `65vh` means 65% of browser height. If the map disappears, check the container height. In the full app `bounds` fits Ukraine and `zoomSnap` allows fractional zoom.
2. `dl.GeoJSON` draws a local outline of Ukraine including Crimea. GeoJSON uses **longitude, latitude**. Leaflet’s `center` expects **latitude, longitude**. This background needs no key or tile service requests.
3. The circle’s radius is in pixels. Hover for a `Tooltip` and click for a `Popup`. Leaflet handles these in the browser. Displaying an existing price requires no server callback.

#### How the month reaches the map

Our `app.py` places `selection` beside `dash.page_container` in [Dash Pages](https://dash.plotly.com/urls). Navigation replaces the contents of the container. Product, unit and years stay in `selection.data`. Only these settings go into browser storage. Individual requests leave the shared cached DataFrame unchanged.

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

Read the arrows as a debugging guide.

- `available_dates` builds label and value pairs. The display shows `08.2026`, the request carries `2026-08-15`. A new selection uses the latest available month within the years. An empty selection gives `([], None)`.
- `show_markets(day, selection)` receives both inputs. Dash sees the dependency through `map-date.value` and waits for the first callback. Changing only the month triggers the second. Check all four outputs.
- The server selects one snapshot, calculates the median before grouping, restores coordinates by original row index and groups points. Replacing `market-points.children` preserves the border and zoom. With no prices, return empty lists for markers and table. `PreventUpdate` would leave stale prices under a new filter.

**Why points?** WFP supplies market coordinates. A filled region might suggest we know the price in every village. Colour compares a market with **that month’s** median. It can change even when price stays flat. The table gives exact numbers without requiring a mouse hover.

## Step 11. Tests { #step-11 }

Taras asks: "You just changed `data.py`. How do you know that the `Ціни і курс` page still shows 86 months? Do you open the browser and click again?" Anna asks herself: "And do I need a browser to check a callback?"

A callback is an ordinary Python function: the Dash decorator registers it, but you can call it directly with any arguments. So most tests need no browser and no server:

```python title="tests/test_callbacks.py"
"""Callbacks are ordinary functions: we call them directly, without a browser."""
import importlib
from pathlib import Path

import pytest
from dash.exceptions import PreventUpdate

import app as final_app  # noqa: F401  — creates Dash(use_pages=True) and registers the pages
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

`tests/conftest.py` adds the app folder to `sys.path`, and `tests/test_data.py` checks the data layer separately (finding `data/`, the cache, units, KPIs, the rate without doubled months).

One test is worth running in a **real browser**: it catches what Python cannot see: JavaScript errors, wrong `id`s, the chain of callbacks. Dash has a `dash_duo` fixture for this (the `dash[testing]` package): it starts a server, opens Chrome through Selenium and closes everything after the test.

```python title="tests/test_ui.py"
"""One browser test with dash_duo: a real server + Chrome.

You need `pip install "dash[testing]"` and Chrome with chromedriver in PATH.
Without chromedriver the test is skipped, and the other tests still run.
"""
import shutil

import pytest

pytestmark = pytest.mark.skipif(shutil.which("chromedriver") is None,
                                reason="chromedriver не знайдено в PATH")


def test_choose_milk_in_litres(dash_duo):
    from app import app

    dash_duo.start_server(app)
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "Хліб (борошно 1 ґатунку)", timeout=20)

    # the menu has 33 products: "Молоко" is below the visible part, so we search for it first
    dash_duo.find_element("#commodity").click()
    dash_duo.find_element(".dash-dropdown-search").send_keys("Молоко")
    dash_duo.find_element(".dash-dropdown-option").click()     # the only option after the search
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "Молоко", timeout=20)
    dash_duo.select_dcc_dropdown("#unit", value="L")
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "грн/л", timeout=20)

    dash_duo.find_element("#tabs .tab:nth-child(2)").click()   # "Markets now"
    dash_duo.wait_for_contains_text("#main-graph .gtitle", "Найдорожче — Kirovohrad", timeout=20)
    assert dash_duo.get_logs() == []
```

The test picks milk (`Молоко`), switches the unit to `L`, opens the `Ринки зараз` tab and expects the title "The most expensive: Kirovohrad".

Run from the `projects/dash_bread` folder:

```bash
pip install pytest "dash[testing]"
pytest tests -q
```

Without `chromedriver` the browser test is skipped (`s`), and the rest pass:

```text
..................................s                                      [100%]
34 passed, 1 skipped
```

With Chrome and `chromedriver` in `PATH` (`--headless` means no browser window):

```bash
pytest tests -q --headless
```

If the browser test passes too, expect 35 passing tests. In `tests/test_markets.py`, inspect the checks for two Kyiv prices, an empty period and a change of unit.

!!! tip "`select_dcc_dropdown` and long menus"
    The helper `dash_duo.select_dcc_dropdown("#commodity", value="Молоко")` clicks an option in an open menu. In a menu of 33 products `Молоко` is below the visible part, and Selenium fails with `ElementClickInterceptedException: element click intercepted`. So the test first types the name into the menu search box (`.dash-dropdown-search`) and clicks the only option left.

## Step 12. Deployment { #step-12 }

Marta Petrivna asks: "Can I have a link, so that I open this on my phone before a trip?" Anna asks herself: "What makes a server that runs in my terminal different from a server that you can trust the internet with?"

`python app.py` is a development server: one process, `debug=True`, not for the internet. On a server Dash is run with **gunicorn**, a WSGI server with several worker processes. It needs a Flask object, which is why `app.py` has the line `server = app.server`:

```bash
gunicorn app:server --bind 0.0.0.0:8050 --workers 2
```

`app:server` means "module `app.py`, variable `server`". Each worker is a separate process with its own copy of the data: two workers, two DataFrames in memory (the price table takes about 9 MB, so this is no problem; with gigabytes of data it would be). gunicorn works on Linux and macOS; on Windows check with `python app.py` or in WSL.

### Free hosting on Render { #render-free }

“If I close my laptop, will you still have the map?”

“Send me the link. Let’s try it on my phone.”

One `Free` web service is enough for a classroom demo. The repository includes a [Blueprint](https://github.com/NikoriakViktor/data-science-visualization/blob/main/projects/dash_bread/render.yaml) describing the environment and commands for Render. Choose **one** deployment method to avoid creating two services.

1. Fork the book repository on GitHub. Make sure your branch includes `projects/dash_bread/render.yaml` and both CSV files under `data/`.
2. In the [Render Dashboard](https://dashboard.render.com/) choose **New → Blueprint**, connect the fork and select the branch. Set **Blueprint Path** to `projects/dash_bread/render.yaml` relative to the repository root.
3. Check that the preview creates one Web Service on **Free**. Adjust the service name in YAML if needed. Apply the configuration, wait for Live and copy the assigned `onrender.com` URL.
4. Open the address with `/map` appended in a private tab on a phone. Change month, tap Kyiv and check both prices. If only the heading appears, inspect the service logs and `/_dash-update-component` responses.

Under the [Free plan](https://render.com/docs/free) the web service sleeps after 15 minutes without inbound traffic. The first visit may take about a minute. The workspace shares 750 free hours per calendar month. Separate build and bandwidth limits apply. Open the page before class. Local file changes are ephemeral, so update CSVs through the repository. See [Blueprints](https://render.com/docs/infrastructure-as-code) and the [YAML specification](https://render.com/docs/blueprint-spec).

#### Alternative. Configure a Web Service manually

The app reads `data/` from the repository root, so the hosting must see the whole repository, not only the `projects/dash_bread` folder. What the repository must have: `projects/dash_bread/` (code, `requirements.txt`), `data/wfp_food_prices_ukr.csv` and `data/exchange-rates_ukr.csv`.

1. Push the repository (your fork of the book) to GitHub.
2. On [render.com](https://render.com) → **New → Web Service** → choose the repository.
3. Fill in the fields (the field names in the Render interface may differ slightly):

    | Field | Value |
    |---|---|
    | Language | `Python 3` |
    | Root Directory | empty (the repository root, so that `data/` is visible) |
    | Build Command | `pip install -r projects/dash_bread/requirements.txt` |
    | Start Command | `gunicorn --chdir projects/dash_bread app:server --bind 0.0.0.0:$PORT --workers 1 --threads 2 --timeout 90 --no-control-socket` |
    | Instance Type | `Free` |

4. **Create Web Service**. Render builds the app and gives an address like `https://<name>.onrender.com`.

`--chdir projects/dash_bread` makes gunicorn go into the app folder, so that `import app`, `pages/` and `assets/` are found; Render fills in the value of the `PORT` environment variable itself. A free service goes to sleep when there are no requests for a long time, and the first request after a pause answers slowly; for a demo to Marta Petrivna this is fine, for daily work it is not.

Check the start command locally from the repository **root**, the same way Render runs it:

```bash
gunicorn --chdir projects/dash_bread app:server --bind 127.0.0.1:8050
```

### Docker

The same app in a container, for any hosting that accepts Docker images. The image is built from the repository **root**, because `data/` lies above `projects/dash_bread`:

```dockerfile title="projects/dash_bread/Dockerfile"
# Build from the repository ROOT, so that the data/ folder is in the context:
#   docker build -f projects/dash_bread/Dockerfile -t dash-bread .
#   docker run --rm -p 8050:8050 dash-bread
FROM python:3.12-slim

WORKDIR /app
COPY projects/dash_bread/requirements.txt projects/dash_bread/requirements.txt
RUN pip install --no-cache-dir -r projects/dash_bread/requirements.txt

# only the two CSV files the app reads, not the whole data/ folder (it has a 32 MB file)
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

Inside the container `find_data_dir()` walks up from `/app/projects/dash_bread/data.py` and finds `/app/data`: the same logic as on your computer.

### What to check before showing it

- [ ] `pytest tests -q` is green;
- [ ] `gunicorn app:server` starts, and `GET /` and `GET /_dash-layout` return 200;
- [ ] there are no red errors in the browser console (F12 → Console);
- [ ] `app.run(...)` has no `debug=True` for production; gunicorn does not call it anyway, because `app.run` is under `if __name__ == "__main__"`.

## Errors and problems { #problems }

| Problem | Cause | Fix |
|---|---|---|
| `ObsoleteAttributeException: app.run_server has been replaced by app.run` | code from an old tutorial, Dash 4 | `app.run(debug=True)` |
| `FileNotFoundError` on `read_csv("data/...")` | a path relative to the current terminal folder | look for `data/` from `__file__`, like `find_data_dir()` |
| the chart does not update, the browser shows "ID not found in layout" | a typo in an `id`, or the component is created later by another callback | fix the `id`; for dynamic components use `suppress_callback_exceptions=True` |
| "Duplicate callback outputs" | two callbacks write to one property | one callback with several `Input`s and `ctx.triggered_id`; or `allow_duplicate=True` |
| the arguments got "mixed up" | the order of function parameters does not match the order of `Input`/`State` in the decorator | all `Input`s first, then `State`, in the same order |
| every click means seconds of waiting | the CSV is read inside a callback | read once: `lru_cache` or at module level; in the callback only filter |
| the data changed "by itself" after a few clicks | a callback changed the cached DataFrame in place | in callbacks only `df[mask]`, `assign`, `groupby`: new objects |
| the chart is empty right after startup | `prevent_initial_call=True` and no initial `figure` | put a figure into the layout or remove `prevent_initial_call` |
| the accent line is under the grey ones | `px.line` on more than 1,000 rows draws WebGL over SVG | `render_mode="svg"` |
| `add_vline` / `add_hline` is invisible with `template="simple_white"` | in the template `shapedefaults` has `line.width = 0`, lines without an explicit width become invisible | set `line_width=` explicitly (in `figures.py` it is `line_width=1.5`) |
| "saw tooth" in January on the rate chart | yearly `Annual value` rows and a second FAO series in `exchange-rates_ukr.csv` | filter by `Element` and `Months != "Annual value"` |
| `PageError: dash.register_page() must be called after app instantiation` | a page module was imported before `Dash(use_pages=True)` | first `import app`, then the pages |
| the styles did not apply | `assets/` is not next to the file that creates `Dash` | move `assets/` or set `assets_folder=` |
| `ElementClickInterceptedException` in `dash_duo` | the menu option is outside the visible part of the list | type text into `.dash-dropdown-search`, then click the option |
| "ModuleNotFoundError: No module named 'app'" on Render | gunicorn starts from the repository root | `gunicorn --chdir projects/dash_bread app:server ...` |

## Summary

| Concept | What to remember |
|---|---|
| `Dash(__name__)`, `app.run(debug=True)` | a Flask server + a React page; `debug` is hot reload and the error panel |
| layout | a tree of `html.*` and `dcc.*`; `id` is the address for callbacks |
| data | a path from `__file__`, read once (`lru_cache`), in callbacks only filter |
| figure | Plotly Express + `update_traces`/`update_layout`/`add_annotation`; a conclusion title from the data |
| callback | `Output` ← function ← `Input`; `State` is read but does not trigger |
| `prevent_initial_call`, `PreventUpdate` | do not compute at startup; "change nothing" |
| chain | the output of one callback is the input of another; Dash handles the order itself |
| `dcc.Tabs`, `dcc.Store` | a tab is one more `Input`; `Store` is the user's state in the browser |
| pages | `use_pages=True`, `register_page`, `page_container`, `@callback` in modules |
| tests | callbacks are ordinary functions; `dash_duo` for one browser test |
| deployment | `server = app.server`, `gunicorn app:server`, Render or Docker |

**What's next:** Streamlit is a different approach to the same dashboard (the script reruns from top to bottom instead of callbacks), see the reference page ["Streamlit"](../reference/streamlit.md); and so that the data does not live in CSV files, [DuckDB and a data lake](../intro_duckdb.md). The next page in the menu is [Practice](../practice/index.md): short notebooks with tasks for chapters 1–5, if you want to strengthen pandas, charts and SQL on the same data.

## 🧭 Check your understanding { #check }

The dashboard works, and now the questions come from those it was built for. Try to answer yourself before you open the answer.

**1. Taras:** "Why `State`? Why not make everything an `Input`, and let the chart update by itself?"

??? success "Answer"

    `Input` starts the callback on every change, `State` is only read at the moment of the call. With the slider as an `Input` the chart would be recalculated for every intermediate year, and Marta Petrivna would see flickering. In step 6 changes of the menu and the slider without a click gave no requests to the server at all: computing happens only when the user said `Показати`.

**2. Marta Petrivna:** "Why do you have the median and not the average price? At least I understand the average."

??? success "Answer"

    Because one market with a strange price drags the average after it. For sugar in April 2022, Kherson with 64.69 UAH/kg raised the mean to 29.50, while the median stayed at 27.74, the price of the other 20 markets. The mean would show a rise across the whole country that never happened.

**3. Taras:** "Why is the product choice kept in `dcc.Store` and not in a global variable? A variable is simpler."

??? success "Answer"

    Users served by the same process share its global variable. Taras could select oil and change Marta Petrivna’s selection too. Each gunicorn worker has its own copy, so the next request could reach a different value. `dcc.Store` keeps the selection in the browser and sends it to a callback that reads `data` as an `Input` or `State`.

**4. Anna asks herself:** "Why did `update_trend` fire although the unit stayed `KG`?"

??? success "Answer"

    Dash does not compare the old and new values: if a callback **wrote** `unit.value`, everyone depending on it starts. In the browser, changing sugar to rice gives two requests, and the title changed to rice. That is why the chain works: the chart always gets the fresh product, even when the unit is the same.

**5. Marta Petrivna:** "You showed that bread gets more expensive faster than the dollar. Why should I believe this is not a 'tuned' chart?"

??? success "Answer"

    Price and rate are turned into an index (the first common month = 100) on one axis, without a second axis whose scale could be chosen so that the lines meet or part. The numbers on the page are computed from the data (`price_vs_rate`), and the test `test_rate_page` watches that the number of common months stays 86: doubled rate months (100 rows instead of 86) would break both the chart and the test.

## Practice { #practice }

There is no separate practice notebook for this chapter: practice here means changing the dashboard itself in `projects/dash_bread/`.

**Task.** Taras suggests: "Also show where bread is **the cheapest**: I will buy there with all the fund's money and deliver to where it is the most expensive." Add a fifth KPI card `Найдешевше` ("The cheapest") to the `Огляд` page. For first grade bread in kilograms, all years, it must show **Dnipropetrovsk, 40.81 UAH/kg** (August 2026).

??? tip "Hint"

    `data.latest_by_market()` already sorts the markets from the cheapest to the most expensive: the most expensive is `latest.iloc[-1]`, so the cheapest is `latest.iloc[0]`. Add two keys to the `data.kpis()` dictionary and one more `kpi_card(...)` in `components.kpi_cards()`; you do not need to change the callbacks, they already return the whole list of cards.

    After the change `pytest tests -q` shows two red tests: `test_kpi_cards_values` and `test_step_08_one_callback_two_outputs` check that there are exactly four cards. These tests are doing their job: update the expectations in them. We checked this path: `home.update_kpis(...)` returns the fifth card `['Найдешевше', 'Dnipropetrovsk', '40.81 грн/кг']`.

## Socratic dialogue. What changed at the market? { #socratic-map }

“Yesterday that dot was green. Today it’s orange. The price went up,” Taras said.

“You switched months,” Solomiia reminded him. “How much was it?”

“Let’s say fifty.”

“And the median?”

“Fifty-five.”

“Keep the price at fifty. What median would change its colour?”

**Pause and pick a number before reading on.**

“Forty-five. Wait. I haven’t even looked at the second price.”

“What will you check now?”

Taras opened both months and wrote down the market name, the unit and the two prices. Then he went back to the list of markets.

“What if a different set of cities reported prices this time?”

Marta Petrivna paused by the board.

“I sign off on the purchase at nine. If you haven’t matched the markets yet, what will I see on screen?”

“I could take the colour off,” Taras offered.

“How will I tell a market where the price stayed the same from one where you’re waiting for a reply?”

**Try writing both labels.** In the first case we have two prices of 50 hryvnias per kilo. In the second we have only the first price.

“‘Was 50, now 50 UAH/kg’ and ‘Waiting for second price’,” Taras read out. “I’ll add the time of the last call to the second one.”

“Good. In the morning I’ll start with the people we need to call back.”

Solomiia went back to Taras’s question about the cities.

“Remember [Mykolaiv and the median](../01a_statistics.ipynb)? What would you do if July and August each had twenty-two markets?”

“Twenty-two and twenty-two… I was going to say everyone’s there. What if one dropped out and another joined?”

He wrote the names in two columns and drew lines between matches.

“For first-grade bread in August 2026 I have all 22 pairs. If there were no lines at all, I could still compare two medians. I couldn’t tell you how the price changed at any particular market.”

**Try this in `projects/dash_bread`.** Compare the sets of market names for one product and unit. Then replace one name in one set with a made-up name. Which check detects the change?

```python
import data

quotes = data.select_prices(data.DEFAULT_COMMODITY, "KG", [2026, 2026])
july = set(quotes.loc[quotes.date.dt.month == 7, "market"])
august = set(quotes.loc[quotes.date.dt.month == 8, "market"])
print(len(july), len(august), len(july & august))
print(july - august, august - july)
```

“Remember our eleven o’clock coffee?” Taras asked. “How about another one on Saturday? No laptop this time.”

“How will you know when I’m there?”

“I’ll be there at half past ten.”

Solomiia hid a smile behind her cup.

That evening a voice message came from the front. Four seconds. A spoon clinked against a metal mug.

> **Maksym**  
> My turn. Can you hear it?

Anna held the phone closer to the kettle and pressed record.

## Documentation { #docs }

- [Basic Callbacks](https://dash.plotly.com/basic-callbacks): `Input`, `Output`, `State`, several outputs and the initial callback call.
- [Advanced Callbacks](https://dash.plotly.com/advanced-callbacks): `PreventUpdate`, `no_update`, `prevent_initial_call`, `ctx.triggered_id` and how Dash orders chains.
- [Sharing Data Between Callbacks](https://dash.plotly.com/sharing-data-between-callbacks): why not global variables and how `dcc.Store` works.
- [Multi-Page Apps](https://dash.plotly.com/urls): `use_pages=True`, `register_page`, `page_container`.
- [Dash Testing](https://dash.plotly.com/testing): the `dash_duo` fixture and browser tests.
- [WebGL vs SVG](https://plotly.com/python/webgl-vs-svg/): when Plotly draws `scattergl` and what it means for the trace order.

### Other sources

- Dash: [documentation](https://dash.plotly.com/), [dcc.Store](https://dash.plotly.com/dash-core-components/store), [External Resources (`assets/`)](https://dash.plotly.com/external-resources), [Deployment](https://dash.plotly.com/deployment)
- Plotly: [Plotly Express](https://plotly.com/python/plotly-express/), [Styling Plotly Express](https://plotly.com/python/styling-plotly-express/), [Hover text and formatting](https://plotly.com/python/hover-text-and-formatting/)
- Deployment: [gunicorn](https://gunicorn.org/), [Render: Deploy a Python web app](https://render.com/docs/deploy-flask)
- Storytelling: Cole Nussbaumer Knaflic, *Storytelling with Data: Let's Practice!* (Wiley, 2019)
- Data: [HDX: Ukraine Food Prices (WFP)](https://data.humdata.org/dataset/wfp-food-prices-for-ukraine), [HDX: Ukraine](https://data.humdata.org/group/ukr); a description of the files is in [`data/README.md`](https://github.com/NikoriakViktor/data-science-visualization/blob/main/data/README.md)

## Next

[Data ethics. But I removed the names](../06_ethics.ipynb). Anna prepares a slide for the board. Taras recognises a household without seeing a single name.
