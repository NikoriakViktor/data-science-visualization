# Loading CSV data in Dash

Lesson 3/12 · [Setup](dash.md#setup) · [Project files](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

From the project directory run `python step_03_data.py`.

## Step 3. Data: read it once { #step-3 }

“I’ll read the table once and delete everything except bread.”

“Then Taras will choose milk,” Anna said.

Solomiia reread the word “delete”.

“Where will I get the milk rows? Open the file again? What have I saved?”

Anna took a folder off the shelf.

“Give me the bread price sheet and leave the folder here.”

“So I keep the whole table handy. Each request gets a separate selection.”

“Saving the result of a read for later calls is called **caching**.”

Solomiia wrote down a check. After a bread query, the shared table should still have its original row count.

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

---

**Try it yourself.** Prepare WFP prices for repeated queries. Check whether filtering for one product changes the original dataset.

← [2. Dash layout and the component tree](dash_02_layout.md) · [4. Display a Plotly figure in Dash with dcc.Graph](dash_04_graph.md) →
