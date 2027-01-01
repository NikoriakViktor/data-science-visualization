# How st.cache_data works in Streamlit

Lesson 3/13 · [Setup](streamlit.md#setup) · [Project files](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

From the project directory run `streamlit run step_03_cache.py`.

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

**Test her prediction.** Find the two `print` calls in step 3. One is inside `load_prices`, the other outside it. Start with an empty cache and rerun the script without editing it. Which message appears twice? In [step 9](streamlit_09_state.md#step-9), open two sessions and reset the years in just one.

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

### The price Taras corrected

“Refresh it,” Taras said. “I fixed the first price in the CSV.”

Solomiia pressed F5. The terminal printed the start message. The old price was still there.

“I know the script ran. And I know he saved the file. Which line would have had to run for me to see his correction?”

Anna covered the function body. “What can the wrapper see when you call it?”

“Same function. Empty parentheses. Yesterday’s file and today’s look exactly alike from here.” Solomiia turned to Taras. “When you send a correction, give the file a revision number. I’ll pass that number into the function.”

That number becomes part of the **cache key**. An unchanged key can return an earlier result. A new revision makes the function read the file again.

**Test the idea on a copy.** Replace `def load_prices():` with `def load_prices(revision):` and call it with `prices = load_prices(st.number_input("Revision", min_value=1, step=1))`. Start at 1. Correct a visible price in your copy of the CSV and rerun with 1, then select 2. Watch the two terminal messages. What happens if you return to 1 while both entries are still cached?

The old price can reappear. The number labels a cached result. It cannot recover an old file once that result is gone.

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

**Try it yourself.** With the original script, predict which message will appear after `load_prices.clear()` runs just before the next call. Explain your prediction to Taras.

← [2. Why Streamlit reruns your script](streamlit_02_rerun.md) · [4. Streamlit sidebar filters](streamlit_04_filters.md) →
