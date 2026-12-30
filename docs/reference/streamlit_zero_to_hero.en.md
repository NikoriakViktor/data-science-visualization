# Streamlit Project with Source Code: Restaurant Dashboard

**In short.** In this project the functions for cafe receipts become a web page: you choose days and shifts and see the revenue at once. Each of the 12 steps is a separate working file that you can run and compare with the previous one. At the end the dashboard accepts your own file, has tests and runs in Docker.

!!! note "📖 The story · a dashboard for the “Smachno” cafe"
    Anna already works at the fund, and Marta Petrivna opens her bread dashboard every morning. In the evening Anna drops into the “Smachno” cafe, where she once wrote her first program, and shows it to Iryna, the owner. Iryna scrolls the page on her phone and asks: “Can I have that too? The till prints a report, but I want to pick a Saturday myself and see how much we earned.”

    Anna can already calculate. She wrote the functions for the bills back then, with Maksym (the book [“Python Fundamentals”](https://nikoriak.dev/python-fundamentals/en/03_functions/01_functions/)). Anna sits down at table seven. For a moment she turns her laptop towards the empty chair opposite. Then she takes a picture of the screen.

    > **Anna**<br>
    > Remember spending half an evening looking for the missing kopeck in my receipts?

    The reply from the front comes the next morning.

    > **Maksym**<br>
    > I found it straight away. You hadn’t finished your coffee.

> **The main question of this chapter** (Iryna asks): “Can I choose the days and shifts myself and see the revenue at once, without asking you to run the program every time?”

**Why the data is not from the cafe.** Anna does not take the guests' bills home. Anna remembers Maksym recommending the open `tips` dataset: 244 bills of one restaurant, with the bill, the tip, the day, the shift and the number of guests. The bills there are in dollars. The columns are the same ones Iryna needs, so we build the dashboard on open data, and Iryna will upload her own file into it at [step 9](#step-9).

Each step is a separate working file in the [`streamlit-restaurant-dashboard`](https://github.com/NikoriakViktor/streamlit-restaurant-dashboard) repository. Run it, look at the result, compare it with the previous step — and only then read the explanation.

<!-- en-only -->
The code on this page has English text. The files in the repository and the screenshots below have a Ukrainian interface; the structure and the numbers are the same.
<!-- /en-only -->

```bash
git clone https://github.com/NikoriakViktor/streamlit-restaurant-dashboard.git
cd streamlit-restaurant-dashboard
pip install -r requirements.txt          # streamlit, plotly, pandas
streamlit run step_01_run.py
```

## Which tools, and why these { #tools }

Before writing code, Anna makes a list. As Maksym taught her, next to each tool she writes why it is there and what would happen without it.

| Tool | What it does in the dashboard | Why this one | When to take another |
|---|---|---|---|
| **Python functions** in `pipeline.py` | filter, enrich and summarize the bills | already written and tested; they know nothing about the screen, so they can be tested separately | millions of rows — pandas or SQL |
| **Streamlit** | turns a script into a web page with filters | the whole interface is in Python, without HTML and JavaScript | many connected elements — [Dash](../dashboards/dash.md) |
| **Plotly** | draws the charts | a tooltip under the cursor, full control over colour and labels | a quick sketch — `st.bar_chart` |
| **`st.session_state`** | remembers Iryna's choice between clicks | ordinary variables disappear after every click | data that must survive closing the tab — a database |
| **`st.cache_data`** | reads the data once | otherwise the reading repeats on every click | a database connection — `st.cache_resource` |
| **pytest and `AppTest`** | check the logic and the interface without a browser | one command instead of clicking by hand | — |
| **Streamlit Community Cloud** or **Docker** | give Iryna a link | the cloud — no server of your own; Docker — the same on any server | — |

## The plan: twelve steps { #plan }

At each step there is someone's question, Anna's attempt, the code, an explanation of how it works and why it is done that way.

| Step | File | Topic | What appears in the dashboard |
|---|---|---|---|
| 1 | `step_01_run.py` | running | a title and the number of bills |
| 2 | `step_02_rerun.py` | **the rerun model** | a “random bill” button and a log in the terminal |
| 3 | `step_03_output.py` | output | four KPIs |
| 4 | `step_04_widgets.py` | widgets | filters for day, shift and number of guests |
| 5 | `step_05_layout.py` | layout | a sidebar, KPIs in a row, tabs |
| 6 | `step_06_charts.py` | data and charts | a revenue chart, a top-5 table |
| 7 | `step_07_state.py` | state | a “Reset filters” button |
| 8 | `step_08_cache.py` | cache | the data is loaded once |
| 9 | `step_09_forms_files.py` | forms and files | your own CSV, a new bill through a form, a report download |
| 10 | `step_10_pages.py` | several pages | “Overview” and “Bills” in the menu |
| 11 | `app.py` | architecture | the full dashboard: 6 charts, tables, explanations |
| 12 | `test_app.py`, `Dockerfile` | production | interface tests, a container |

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph A["basics: script → page"]
        direction LR
        S1["1 running"] --> S2["2 rerun"] --> S3["3 KPIs"] --> S4["4 filters"]
    end
    subgraph B["dashboard"]
        direction LR
        S5["5 layout"] --> S6["6 charts"] --> S7["7 state"] --> S8["8 cache"]
    end
    subgraph C["app"]
        direction LR
        S9["9 forms and files"] --> S10["10 pages"] --> S11["11 app.py"] --> S12["12 tests and Docker"]
    end
    A --> B --> C

    class S1,S3,S4,S5,S6,S9,S10 step
    class S2,S7,S8 warning
    class S11,S12 success
```

The orange steps — **2, 7 and 8** — are the most important. Whoever understands the script rerun understands why state and cache are needed. Whoever skips it sees “magic” and strange bugs in Streamlit.

A full description of each function is in the [Streamlit reference](streamlit.md). Here there is only what a step needs.

---

## Step 1. The first run { #step-1 }

Anna opens an empty file. She asks herself the first question: “What is the least that has to appear in the browser so that I know everything works together: Streamlit, my functions and the data?” The answer: a title, the number of bills and one bill. No charts.

**Tools:** `st.title` and `st.write`. `st.write` chooses how to show a value itself, so there is nothing better for a first check.

```python
# step_01_run.py
import streamlit as st

from pipeline import load_orders

st.title("🍽️ Bistro Analytics")

orders = load_orders()
st.write("Bills in the data:", len(orders))
st.write("First bill:", orders[0]._asdict())
```

```bash
streamlit run step_01_run.py
```

**Result:** in the browser at `http://localhost:8501`:

![Step 1: the title, 244 bills and the first bill as JSON](img/streamlit_steps/step_01_run.png)

**How it works.** `load_orders()` is the same function from `pipeline.py` that returns `list[Order]`. Streamlit does not change it: we only replaced `print` with `st.write`. `._asdict()` turns a `NamedTuple` into a dictionary, and `st.write` shows the dictionary as a JSON tree.

**Where Anna stumbled.** Out of habit she ran the file as an ordinary script, `python step_01_run.py`. The page did not open, and the terminal showed:

```text
Warning: to view this Streamlit app on a browser, run it with the following
command:
```

Python ran the file and finished. But the page needs a server that waits for the browser, and it is `streamlit run` that starts it.

**Why this way.** Anna started with the smallest thing that goes the whole way from the data to the browser. If she had written the whole dashboard at once and it had not opened, she would have had to look for the cause in a hundred lines. Here there are six.

**The rule.** Run with `streamlit run file.py`, not `python file.py`. More, including this typical mistake: [reference, section 1](streamlit.md#run).

---

## Step 2. The rerun model { #step-2 }

Iryna looks at the single bill: “And where are the others?” Anna adds a “Show a random bill” button. Anna imagines Maksym asking, “And what does Python do between two clicks? Does it wait for her, like `input()`?” Anna does not know, so she adds a `print` at the start of the file and looks at the terminal.

**Tools:** `st.button` — the simplest user action — and an ordinary `print`, which writes to the terminal and not to the page, so it shows what the script itself does.

🤔 **Predict first:** Iryna opened the page and pressed the button twice. How many times will the first line of the file run: once, twice or three times?

```python
# step_02_rerun.py — new compared with step 1
print("▶ script started")
orders = load_orders()
print(f"  load_orders(): {len(orders)} bills")

# ...
if st.button("Show a random bill"):
    order = random.choice(orders)
    print("  button pressed, chosen:", order)
    st.write(order._asdict())
```

**Result.** We opened the page and pressed the button twice. In the terminal (your random bills will be different):

```text
▶ script started
  load_orders(): 244 bills
▶ script started
  load_orders(): 244 bills
  button pressed, chosen: Order(total_bill=20.29, tip=3.21, sex='Male', smoker='Yes', day='Sat', time='Dinner', size=2)
▶ script started
  load_orders(): 244 bills
  button pressed, chosen: Order(total_bill=13.13, tip=2.0, sex='Male', smoker='No', day='Sun', time='Dinner', size=2)
```

![Step 2: the button and a random bill](img/streamlit_steps/step_02_rerun.png)

**How it works.** Every click **runs the whole file again, from the first line to the last**. So `▶ script started` is printed three times, and `load_orders()` reads the data three times. `st.button` returns `True` only in the run caused by the click.

**Why Streamlit works this way.** A script that runs from top to bottom every time reads like an ordinary program: you do not need to describe which button updates what. The price is extra work on every click. Anna's next two problems, forgetfulness (step 7) and repeated reading (step 8), grow from exactly this.

**The rule.** A Streamlit app is a script that reruns after every action of the user. Everything else follows from this: ordinary variables live for one run ([step 7](#step-7)), and expensive operations need a cache ([step 8](#step-8)). More: [reference, section 2](streamlit.md#rerun).

??? question "Check yourself"

    How many times does `load_orders()` run if you open the page and press the button five times?

??? success "Answer"

    Six: once when the page opens and once per click. The cache in step 8 fixes exactly this.

---

## Step 3. Output: KPIs { #step-3 }

Iryna: “I can see bills on the till too. Tell me at a glance: how much did we earn?” Anna asks herself: “Which numbers will Iryna manage to read while the coffee is brewing?” She chooses four: revenue, tips, average bill and average tip percentage.

**Tools:** `calc_kpis()`, a function Anna wrote back for the till, and `st.metric`, a big number with a label. `st.write` would also work, but then the numbers would get lost in the text.

```python
# step_03_output.py
from pipeline import calc_kpis, enrich_all, load_orders

orders = load_orders()
kpis = calc_kpis(enrich_all(orders))      # transformer → reducer, as in the “Functions” chapter

st.caption(f"Restaurant analytics · {kpis['count']} bills")
st.metric("💰 Revenue", f"${kpis['revenue']:,.0f}")
st.metric("✨ Tips", f"${kpis['tips']:,.0f}")
st.metric("🧾 Average bill", f"${kpis['avg_bill']:.2f}")
st.metric("📊 Average tip", f"{kpis['avg_tip_pct']:.1f}%")
```

![Step 3: four KPIs one under another](img/streamlit_steps/step_03_output.png)

**How it works.** `calc_kpis()` is a reducer: many bills → one dictionary of numbers. `st.metric` shows a number in a large font with a label. The formatting uses ordinary f-strings: `:,.0f` adds a thousands separator, `.2f` gives two decimal places.

**Why this way.** Anna did not write a single addition in this file. `calc_kpis()` calculates the revenue, and it will calculate it in the tests and in the next steps too. If the sum were calculated right inside `st.metric(...)`, at step 10 you would have to maintain several copies of one formula.

**The rule.** The interface does not calculate — it calls a function and shows the result. The KPIs are one under another because elements appear in the order the code runs. How to put them in a row is in [step 5](#step-5). Other output elements: [reference, section 3](streamlit.md#output).

---

## Step 4. Widgets: filters { #step-4 }

Iryna: “That is for the whole period. How much does Saturday bring in?” Anna could add four more numbers for Saturday. Then for Sunday. Then for Saturday dinner… “What repeats here?” she asks herself. The calculation repeats, and only the arguments change. So Iryna should choose the arguments.

**Tools:** `st.multiselect` — several options from a list, `st.slider` — a range of numbers, `apply_filters()` — a ready-made filter of bills.

```python
# step_04_widgets.py
days = st.multiselect("Day", list(DAY_UA), default=list(DAY_UA), format_func=DAY_UA.get)
times = st.multiselect("Shift", list(TIME_UA), default=list(TIME_UA), format_func=TIME_UA.get)
size_range = st.slider("Guests at the table", 1, 6, (1, 6))

filtered = apply_filters(
    orders, days, times,
    smoker=list(SMOKER_UA), size_range=size_range, bill_range=(0.0, 55.0), sexes=list(SEX_UA),
)
if not filtered:
    st.warning("No bills for the selected filters.")
    st.stop()

kpis = calc_kpis(enrich_all(filtered))
st.caption(f"{kpis['count']} of {len(orders)} bills")
```

![Step 4: filters above the KPIs](img/streamlit_steps/step_04_widgets.png)

**Result.** We kept only Saturday — `87 of 244 bills`, revenue `$1,778`. We removed all the days — a yellow warning, and the KPIs disappeared.

**How it works.** A widget is a function that **returns** the current value: `st.multiselect` gives a list of chosen codes (`['Sat']`), `st.slider` with the tuple `(1, 6)` gives a pair of numbers. These values go straight into the arguments of `apply_filters()` — the predicates from `pipeline.py`. `format_func=DAY_UA.get` shows «Субота» (Saturday, in the Ukrainian labels of `pipeline.py`), but returns the code `"Sat"`, which the logic works with. `st.stop()` stops the script: the rest of the page is not drawn.

**Where Anna stumbled.** At first she did not check for an empty choice. Iryna removed all the days, and the dashboard calmly showed revenue `$0` and an average bill of `$0.00`. There is no error, but the conclusion is false: as if the cafe had earned nothing. So before the calculation stands `if not filtered:` with an explanation and `st.stop()`.

**Why this way.** Zero and “no data” are different answers. An empty choice is an ordinary action of the user, not a failure, so Anna shows a warning, not an error.

**The rule.** You change a filter → the script reruns → the widget returns a new value → the function gets a new argument. A table of all widgets and what they return: [reference, section 4](streamlit.md#widgets).

---

## Step 5. Layout: sidebar, columns, tabs { #step-5 }

Iryna opens the dashboard on a laptop and sees three filters taking half the screen. “Where are the numbers?” — and scrolls down. Anna asks herself: “What should Iryna see first, and what does she need only now and then?” The numbers should come first, and the filters can wait at the side.

**Tools:** `st.sidebar` — a place for settings, `st.columns` — numbers in a row, `st.tabs` — details that are not needed at once.

```python
# step_05_layout.py — new compared with step 4
st.set_page_config(page_title="Bistro Analytics", page_icon="🍽️", layout="wide")

with st.sidebar:                                  # everything inside goes to the sidebar
    st.header("Filters")
    days = st.multiselect(...)
    times = st.multiselect(...)
    size_range = st.slider(...)

k1, k2, k3, k4 = st.columns(4)                    # four columns
k1.metric("💰 Revenue", f"${kpis['revenue']:,.0f}")
k2.metric("✨ Tips", f"${kpis['tips']:,.0f}")
# ...

tab_summary, tab_orders = st.tabs(["📊 Summary", "📋 Bills"])
with tab_summary:
    st.write(f"Average table — {kpis['avg_size']} guests.")
```

![Step 5: filters in the sidebar, KPIs in a row, tabs](img/streamlit_steps/step_05_layout.png)

**How it works.** The filter code did not change — only **where** it draws. `with st.sidebar:` puts the elements into the sidebar, `st.columns(4)` returns four containers, and `k1.metric(...)` draws in the first of them. `layout="wide"` stretches the page to the full window width.

**Why this way.** Four numbers in a row can be compared without scrolling. Filters in the sidebar are always at hand and do not push the answer down. Tabs hide details, but remember the rerun: the code of **all** tabs runs every time, a tab only hides the result.

**The rule.** You choose a container in two ways: with a `with container:` block (for several elements) or with the method `container.element(...)` (for one). All containers: [reference, section 5](streamlit.md#layout).

---

## Step 6. Data and charts { #step-6 }

Iryna: “Saturday is better than Sunday, I can see that. But why?” Anna understands that one number is not enough: the days have to be put side by side.

**Tools:** Plotly for the chart and `st.dataframe` for the table. Anna started with `st.bar_chart`: one line, and there is a chart. But she needs a label with the sum above each bar, and in Plotly this is controlled by the `text` and `textposition` parameters.

Now, instead of separate `apply_filters` → `enrich_all` → `calc_kpis`, we call one function from `pipeline.py` — `run_pipeline()`. It returns a dictionary with everything needed: `kpis`, `by_day`, `top_tips`…

```python
# step_06_charts.py
data = run_pipeline(orders, days, times, list(SMOKER_UA), size_range, (0.0, 55.0), list(SEX_UA))

tab_chart, tab_orders = st.tabs(["📊 Revenue by day", "📋 Top 5 by tip"])
with tab_chart:
    rows = data["by_day"]
    fig = go.Figure(go.Bar(
        x=[r["day_ua"] for r in rows], y=[r["revenue"] for r in rows], marker_color="#2a78d6",
        text=[f"${r['revenue']:,.0f}" for r in rows], textposition="outside", cliponaxis=False,
    ))
    fig.update_layout(height=320, margin={"t": 30, "b": 10}, yaxis_title="Revenue, $")
    st.plotly_chart(fig)
with tab_orders:
    st.dataframe(
        [{"Day": o.day_ua, "Shift": o.time_ua, "Guests": o.size,
          "Bill": o.total_bill, "Tip": o.tip, "Tip, %": o.tip_pct}
         for o in data["top_tips"]],
        hide_index=True,
        column_config={
            "Bill": st.column_config.NumberColumn("Bill, $", format="$%.2f"),
            "Tip": st.column_config.NumberColumn("Tip, $", format="$%.2f"),
        },
    )
```

![Step 6: a chart of revenue by day in a tab](img/streamlit_steps/step_06_charts.png)

**How it works.** Plotly builds the chart — Streamlit only shows the ready figure with `st.plotly_chart(fig)`. `st.dataframe` accepts an ordinary list of dictionaries, pandas is not needed; `column_config` sets the column format (`$19.79` instead of `19.79`).

**What Iryna saw.** Saturday brought `$1,778`, Sunday `$1,627`. But the average bill on Sunday is bigger: `$21.41` against `$20.44`. Saturday wins not through generosity but through numbers: 87 bills against 76. An answer like this is exactly what a dashboard is for.

**Why this way.** All bars are one colour because we compare one quantity: different colours would hint at a difference that does not exist. One call of `run_pipeline()` instead of three guarantees that the chart, the table and the KPIs are calculated from the same bills.

**The rule.** The logic prepares the data for charts (`group_by_day()` is a reducer), and the interface only turns it into a figure. Built-in charts, column formats, an editable table: [reference, section 6](streamlit.md#data).

---

## Step 7. State: the “Reset filters” button { #step-7 }

Iryna clicked a lot of filters, got distracted by a guest and came back: “And how was it at the start?”

**Tools:** `st.session_state` — a dictionary that survives a rerun — and the `on_click` callback — a function that Streamlit calls before the rerun.

**A naive attempt.** Anna writes what seems obvious:

```python
days = st.multiselect("Day", list(DAY_UA), default=list(DAY_UA))
if st.button("Reset"):
    days = list(DAY_UA)
st.write(f"calculating for: {days}")
```

🤔 **Predict first:** Iryna chose only Saturday and pressed “Reset”. What will the text show, and what will the filter itself show?

```text
chose Saturday    → calculating for: ['Sat']                        | in the filter: ['Sat']
pressed “Reset”   → calculating for: ['Thur', 'Fri', 'Sat', 'Sun'] | in the filter: ['Sat']
the next action   → calculating for: ['Sat']                        | in the filter: ['Sat']
```

The worst kind of mistake: the numbers are for all days, and the filter says Saturday. Anna changed her variable, not the widget. On the next rerun the widget returned its value, and the “reset” disappeared.

**A second attempt** — to change the value of the widget itself one line lower, through `st.session_state["f_day"] = ...`. Streamlit refuses:

```text
`st.session_state['f_day']` cannot be modified after the widget with that key is instantiated.
```

The widget has already been drawn, so it is too late to change it. The question narrowed down to: “Which moment comes **before** the widget is created?” It is the callback.

```python
# step_07_state.py
DEFAULTS = {                     # initial values — in one place
    "f_day": list(DAY_UA),
    "f_time": list(TIME_UA),
    "f_size": (1, 6),
}


def reset_filters():
    """Callback: runs BEFORE the rerun, so it can change widget values."""
    for key, value in DEFAULTS.items():
        st.session_state[key] = value


for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)

with st.sidebar:
    days = st.multiselect("Day", list(DAY_UA), format_func=DAY_UA.get, key="f_day")
    times = st.multiselect("Shift", list(TIME_UA), format_func=TIME_UA.get, key="f_time")
    size_range = st.slider("Guests at the table", 1, 6, key="f_size")
    st.button("Reset filters", on_click=reset_filters)
```

![Step 7: the “Reset filters” button in the sidebar](img/streamlit_steps/step_07_state.png)

**Result.** We chose only Sunday — revenue `$1,627`. We pressed “Reset filters” — all four days again and `$4,828`.

**How it works.**

1. `key="f_day"` — the widget keeps its value in `st.session_state["f_day"]`. This dictionary **survives reruns**, unlike ordinary variables.
2. `setdefault` puts in the initial value only on the first run. So the widgets have no `default=`: there is one source of truth, `DEFAULTS`.
3. `on_click=reset_filters` is a callback. Streamlit calls it after the click but **before** the rerun. At the time of the callback the widgets do not exist yet, so you can change their values.

```mermaid
sequenceDiagram
    participant U as User
    participant S as Streamlit
    participant C as reset_filters()
    participant A as step_07_state.py

    U->>S: click “Reset filters”
    S->>C: the callback first
    C->>S: session_state[f_day] = all days
    S->>A: rerun from top to bottom
    A->>S: multiselect(key="f_day") → all days
    S->>U: a page with the filters reset
```

**Why this way.** The initial values are in one dictionary, `DEFAULTS`. Both the first run and the button read them. When a new filter appears, we add one line, and “Reset” already knows about it.

**The rule.** A value that must live longer than one click goes into `st.session_state`. Change a widget's value in a callback or before the widget is created; after that you get `StreamlitWidgetAlreadyInstantiatedError`. More: [reference, section 7](streamlit.md#state).

---

## Step 8. Cache: the data once { #step-8 }

Solomiia notices the repeated lines in the terminal from step 2 and asks: “Why read the bills again if Iryna only changed the day?” Anna measures: `load_orders()` takes about 7 ms for 244 bills. Not visible to the eye. “And if there are three years of bills and they are in a database?” Then Iryna will wait on every click.

**Tools:** the `@st.cache_data` decorator. Anna could put the bills into `session_state`, but every visitor has their own, while the cache is shared: the second person who opens the page no longer waits for the reading.

```python
# step_08_cache.py
@st.cache_data
def cached_orders():
    print("  cached_orders(): loading bills")   # seen only on the first call
    return load_orders()


print("▶ script started")
orders = cached_orders()

with st.sidebar:
    days = st.multiselect(...)
    if st.button("Refresh data"):
        cached_orders.clear()          # the next call will load the bills again
        st.rerun()
```

**Result.** We opened the page and changed a filter twice. Compare with step 2:

```text
▶ script started
  cached_orders(): loading bills
▶ script started
▶ script started
```

![Step 8: revenue and the “Refresh data” button](img/streamlit_steps/step_08_cache.png)

**How it works.** The script still reruns on every change, but `cached_orders()` ran only on the first run. After that `@st.cache_data` returns the saved result (a copy, so you cannot spoil the cache by accident). `cached_orders.clear()` empties the cache — this is how the “Refresh data” button works.

**Why this way.** We cache the reading, not the filters. Reading is expensive and always gives the same result, while a filter is cheap and has countless combinations: each would take its own place in the cache. The “Refresh data” button is needed because the cache does not know that the file has changed.

**The rule.** Data (a file, an API request) — `@st.cache_data`; resources that cannot be copied (a database connection, a model) — `@st.cache_resource`. A cached function should depend only on its arguments, like a pure function from `pipeline.py`. The `ttl` and `max_entries` parameters: [reference, section 8](streamlit.md#cache).

---

## Step 9. Forms and files { #step-9 }

Now comes the moment it was all started for. Iryna: “Nice. But it is someone else's restaurant. Where is mine?” And she adds two more requests: to add a bill that someone forgot to ring up, and to take a table away for the accountant.

**Tools:** `st.file_uploader` — to accept a file, `st.form` — to collect several fields and send them together, `st.download_button` — to give out a file.

```python
# step_09_forms_files.py — the main part
def read_csv(uploaded_file):
    """UploadedFile → list[Order]: the same transformer orders_from_rows() as for the tips dataset."""
    text = uploaded_file.getvalue().decode("utf-8")
    return orders_from_rows(csv.DictReader(io.StringIO(text)))


st.session_state.setdefault("added", [])     # bills added through the form

with st.sidebar:
    uploaded = st.file_uploader("Your own CSV with bills", type=["csv"])

orders = read_csv(uploaded) if uploaded is not None else cached_orders()
orders = orders + st.session_state.added

with st.form("new_order", clear_on_submit=True):      # no rerun until “Add” is pressed
    bill = c1.number_input("Bill, $", 1.0, 500.0, 20.0)
    # ... 6 more fields
    if st.form_submit_button("Add"):
        st.session_state.added.append(Order(bill, tip, sex, smoker, day, time, int(size)))
        st.rerun()                                     # redraw the KPIs with the new bill

st.download_button("⬇️ Download bills (CSV)", data=to_csv(orders),
                   file_name="orders.csv", mime="text/csv")
```

![Step 9: CSV upload, a form for a new bill, a download button](img/streamlit_steps/step_09_forms_files.png)

**Result.** We entered a bill of $100 and pressed “Add” — `🧾 Bills: 245`, revenue `$4,928`, “Added by hand: 1”.

**How it works.**

- **The file.** `st.file_uploader` returns `None` or an `UploadedFile` — an object that looks like an open file. Then comes **the same** transformer, `orders_from_rows()`, that turns the rows of the tips dataset into `Order`. The logic did not need changing: it accepts any rows with the right keys.
- **The form.** While the user fills in seven fields, the script does not rerun even once. A rerun happens only after “Add”. Without a form, every field would recalculate the page.
- **State.** The added bills live in `st.session_state.added` — otherwise they would disappear on the next click.
- **The report.** `st.download_button` gives out a CSV string as a file.

**Why a form if there are ordinary fields?** Anna tried without one. Seven fields and a button gave eight reruns of the script for one bill, one for each change. With a form there is no rerun until “Add” is pressed.

**Where Anna stumbled.** Iryna uploaded a file saved from Excel and saw a red block instead of the dashboard. There turned out to be two causes:

| What is in the file | Error | Why |
|---|---|---|
| columns `Date`, `Amount` | `KeyError: 'total_bill'` | the function looks for a column by its name |
| `185,50` with a comma | `ValueError: could not convert string to float: '185,50'` | Python expects a dot |

Anna advises starting from the other side: press “Download bills (CSV)” and fill this file with your own rows. The columns there are already right. The dashboard cannot convert other formats yet, and that is an honest limit of this step.

**Why the logic did not need changing.** `orders_from_rows()` accepts any rows with the right keys and does not ask where they come from. So the new source became one line of code, not a second program.

!!! warning "Guests' bills are other people's data"
    A file from `st.file_uploader` goes to the server where the app runs. Iryna opens the cafe's real bills in a dashboard running on her own computer, not in a public cloud.

**The rule.** Several fields that make sense only together go into an `st.form`. Details and limits of forms: [reference, section 10](streamlit.md#forms); files: [section 15](streamlit.md#files).

---

## Step 10. Several pages { #step-10 }

Iryna shows the dashboard to the accountant, and they argue: one needs charts, the other the whole table. Anna asks herself: “What is common to both, and what belongs to each?” The filter is common, the content differs.

**Tools:** `st.Page` and `st.navigation`. Why not the tabs from step 5? The code of all tabs runs on every rerun, but of the pages only the chosen one runs.

```python
# step_10_pages.py
def overview_page():
    st.title("📊 Overview")
    # KPIs and a chart from data


def orders_page():
    st.title("📋 Bills")
    st.dataframe(...)
    st.page_link(OVERVIEW, label="← To the overview")


# Shared by all pages: filters and one call of pipeline
with st.sidebar:
    days = st.multiselect(...)
data = run_pipeline(cached_orders(), days, ...)

OVERVIEW = st.Page(overview_page, title="Overview", icon="📊", default=True)
ORDERS = st.Page(orders_page, title="Bills", icon="📋")
page = st.navigation([OVERVIEW, ORDERS])
page.run()                       # run the chosen page
```

=== "Overview"

    ![Step 10: the “Overview” page](img/streamlit_steps/step_10_pages.png)

=== "Bills"

    ![Step 10: the “Bills” page with a table](img/streamlit_steps/step_10_pages_orders.png)

**How it works.** `st.Page` makes a page from a function (or from a separate file), `st.navigation` makes a menu in the sidebar. The code before `page.run()` runs on every page — so the filter and `run_pipeline()` are shared. `page.run()` calls the function of the chosen page.

**Why this way.** The filter and `run_pipeline()` stand before `page.run()`, so both pages show the same bills. If the filter lived on each page separately, the chart and the table could talk about different days.

**The rule.** What is shared goes before `page.run()`, what belongs to a page goes into its function. Pages from separate files, menu sections, `st.switch_page`: [reference, section 14](streamlit.md#pages).

---

## Step 11. The full dashboard: `app.py` { #step-11 }

Anna has ten small files, and each can do one thing. Solomiia asks, “How many lines of logic will you have to rewrite to put it all together?” Anna assembles six filters, four KPIs, six charts, tables, a reset button and a “how it works” explanation. New lines of logic: zero — everything is already in `pipeline.py`.

**Tools:** the same as in steps 1–8.

```bash
streamlit run app.py
```

![Step 11: the full Bistro Analytics dashboard](img/streamlit_steps/app.png)

Open [`app.py`](https://github.com/NikoriakViktor/streamlit-restaurant-dashboard/blob/main/app.py) and find each of steps 1–8 in it. There is almost nothing new there — only more charts made the same way.

**Architecture.** Look at what the whole dashboard rests on:

```python
data = run_pipeline(ALL_ORDERS, days, times, smoker, size_range, bill_range, sexes)
```

One call on every rerun. `app.py` reads the filters, calls the logic and draws the result — and does not calculate anything itself. `pipeline.py` does not import `streamlit` at all.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    W["app.py: filters<br>st.multiselect, st.slider"]
    P["pipeline.py: run_pipeline(...)<br>without import streamlit"]
    V["app.py: KPIs, charts,<br>tables"]
    T1["test_pipeline.py<br>logic without a browser"]
    T2["test_app.py<br>interface without a browser"]

    W -->|"arguments"| P
    P -->|"a dictionary of results"| V
    T1 --> P
    T2 --> W

    class W,V step
    class P success
    class T1,T2 decision
```

What this gives:

- **The logic can be checked without Streamlit and without the internet**: `python test_pipeline.py`.
- **The interface can be replaced**: the same `run_pipeline()` works in a notebook, a Telegram bot or FastAPI. It is the same in the weather app on a REST API: the Streamlit map is only one of the clients of the Meteo API.
- **A new data source does not break the logic**: at step 9 the user's CSV went through the same `orders_from_rows()`.

More: [reference, section 18](streamlit.md#architecture).

---

## Step 12. Production: tests and Docker { #step-12 }

Iryna has been using the dashboard for a week and asks for a new filter. Anna adds it in ten minutes and freezes: “And does the rest still work?” She does not want to check six filters by hand after every change. And Iryna also asks: “Can I have a link? I won't carry your laptop around with me.”

**Tools:** `pytest` runs checks with one command, `AppTest` opens a page without a browser, Docker and Community Cloud give Iryna an address.

### Interface tests

`AppTest` runs `app.py` without a browser: you can change filters from code and check what is shown.

```python
# test_app.py
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

TIMEOUT = 60
STEPS = sorted(Path(__file__).parent.glob("step_*.py"))


def run_app():
    return AppTest.from_file("app.py", default_timeout=TIMEOUT).run()


def test_app_starts_with_all_orders():
    at = run_app()
    assert not at.exception
    assert at.title[0].value == "🍽️ Bistro Analytics"
    assert "244 of 244 bills" in at.caption[0].value
    assert len(at.metric) == 4


def test_day_filter_changes_kpis():
    at = run_app()
    revenue_all = at.metric[0].value

    at.multiselect(key="f_day").set_value(["Sat"]).run()

    assert "87 of 244 bills" in at.caption[0].value
    assert at.metric[0].value != revenue_all


def test_empty_filter_shows_warning():
    at = run_app()
    at.multiselect(key="f_day").set_value([]).run()

    assert "No bills" in at.warning[0].value
    assert len(at.metric) == 0          # st.stop(): the KPIs are not drawn


def test_reset_button_restores_defaults():
    at = run_app()
    at.multiselect(key="f_day").set_value(["Sun"]).run()

    at.button[0].click().run()          # “Reset filters”

    assert at.multiselect(key="f_day").value == ["Thur", "Fri", "Sat", "Sun"]
    assert "244 of 244 bills" in at.caption[0].value


@pytest.mark.parametrize("step", STEPS, ids=[s.name for s in STEPS])
def test_every_step_runs(step):
    at = AppTest.from_file(str(step), default_timeout=TIMEOUT).run()
    assert not at.exception
```

```bash
pytest test_app.py test_pipeline.py
```

```text
...................                                                      [100%]
19 passed
```

Four interface tests, ten runs of the `step_*.py` files (does any of them crash) and five logic tests. Most checks go on the logic (`test_pipeline.py`): they are fast and need no internet. The interface tests only make sure that the widgets are connected to `run_pipeline()` correctly.

### Docker

```dockerfile
# Dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY pipeline.py app.py ./

EXPOSE 8501
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
```

```bash
docker build -t bistro .
docker run -p 8501:8501 bistro      # → http://localhost:8501
```

- `--server.address=0.0.0.0` — otherwise the app in the container is not visible from outside.
- `HEALTHCHECK` calls `/_stcore/health`: Docker sees whether the server is alive.
- Only `pipeline.py` and `app.py` go into the container — the steps and tests are not needed there.
- **Why Docker:** the server will have the same versions of Python and the libraries as Anna's machine. “It works on my machine” stops being an excuse.

### Streamlit Community Cloud

Without your own server: fork the [`streamlit-restaurant-dashboard`](https://github.com/NikoriakViktor/streamlit-restaurant-dashboard) repository, on [share.streamlit.io](https://share.streamlit.io) press **Create app** and give your fork, the `main` branch and the file `app.py`. The data comes with plotly, no secrets are needed. After 12 hours without visitors the app falls asleep; you can wake it with a button on the page ([documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app)).

Secrets, `config.toml` and nginx: [reference, sections 17 and 20](streamlit.md#config).

---

## How the story ended { #solution }

Iryna opens the link on her phone, chooses Saturday and dinner and sees the answer herself. She no longer calls Anna with “how much was it on Saturday?” She calls with a better question: “Why are the bills bigger on Sunday?”

Look back at the way. Almost every step began not with a Streamlit function but with a question that the previous step did not answer:

| Question | Anna's solution | Tool |
|---|---|---|
| Does everything work together? | the smallest page | `streamlit run`, `st.write` |
| How much did we earn? | four numbers | `calc_kpis()`, `st.metric` |
| And on Saturday? | Iryna chooses the arguments | `st.multiselect`, `st.slider` |
| Where are the numbers? | filters to the side, the answer on top | `st.sidebar`, `st.columns` |
| Why is Saturday better? | days side by side | Plotly |
| How was it at the start? | state and a callback | `st.session_state`, `on_click` |
| Why read it again? | read once | `@st.cache_data` |
| Where are my bills? | the same code, another source | `st.file_uploader`, `st.form` |
| Does the rest still work? | a check with one command | `pytest`, `AppTest` |

## 🧭 Check your understanding { #check }

**1.** Why is `calc_kpis()` in `pipeline.py` and not in `app.py`?

??? success "Answer"

    To check the calculation without a page and to use it in several places: on both pages of step 10, in tests, in a notebook. `app.py` only shows the result.

**2.** Why does the “Reset” button work through `on_click` and not through `if st.button(...)`?

??? success "Answer"

    Inside the `if` the widgets are already created, and it is too late to change their values. A callback runs before the rerun, so the widgets are created with the new values from the start.

**3.** Why do we cache `load_orders()` and not `apply_filters()`?

??? success "Answer"

    Reading is expensive and always gives the same result. A filter is cheap, there are countless combinations, and each would take a place in the cache.

**4.** Iryna removed all the days. Why is showing `$0` worse than a warning?

??? success "Answer"

    `$0` looks like a fact about the cafe, although in reality no data was chosen. A warning says what happened and what to change.

## What's next: do it yourself

Each task is a new step towards the same dashboard. Add the logic to `pipeline.py` (with a test in `test_pipeline.py`) and the interface to `app.py`.

1. **A new filter.** “Only bills where the tip is more than N %”: a new predicate `pred_tip_pct`, a parameter in `apply_filters`, a slider in the sidebar, a value in `DEFAULTS`.
2. **A new KPI.** “Average number of guests” — the value is already in `calc_kpis()`, add a fifth column.
3. **A link with a filter.** Save the chosen days in the page address with `st.query_params`, so that the link can be shared ([reference, section 14](streamlit.md#pages)).
4. **Your own report.** A “Download report by day” button that turns `group_by_day()` into CSV.
5. **A test.** Write an `AppTest` that checks your new filter.

**Growth point.** Iryna taps the “Friday” bar, and the chart shows but does not answer. How to turn it into a button, and what changes when the script no longer reruns: [Dash from zero](dash_zero_to_hero.md), the same dashboard on a different model.

## Documentation { #docs }

- [Streamlit: Basic concepts](https://docs.streamlit.io/get-started/fundamentals/main-concepts) — the rerun model, widgets, layout.
- [Streamlit: Session State](https://docs.streamlit.io/develop/concepts/architecture/session-state) — state and callbacks.
- [Streamlit: Caching](https://docs.streamlit.io/develop/concepts/architecture/caching) — `cache_data` and `cache_resource`.
- [Streamlit: App testing](https://docs.streamlit.io/develop/concepts/app-testing) — `AppTest`.
- [Plotly: Bar charts](https://plotly.com/python/bar-charts/) — bars, labels, colours.
