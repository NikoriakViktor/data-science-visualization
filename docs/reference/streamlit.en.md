# Streamlit Cheat Sheet and Guide: Widgets, State, Cache

**In short.** Streamlit is a library that turns an ordinary Python script into a web page without HTML and JavaScript. After every action the script runs again from top to bottom. To keep a value between runs use `st.session_state`, and to avoid reading the data again use `st.cache_data`.

Streamlit turns an ordinary Python script into a web page: filters, buttons, tables, charts. No HTML, CSS or JavaScript. You write `st.slider(...)`, a slider appears in the browser, and its value comes straight back into your variable.

The interfaces of several projects in this book and its neighbours are built with Streamlit:

| Topic | App | What it shows of Streamlit |
|---|---|---|
| Functions | [`streamlit-restaurant-dashboard`](https://github.com/NikoriakViktor/streamlit-restaurant-dashboard) — Bistro Analytics | sidebar filters, `session_state`, `cache_data`, KPIs, Plotly charts |
| A dashboard for the fund | [`streamlit-bread-dashboard`](https://github.com/NikoriakViktor/streamlit-bread-dashboard) — “Bread by oblast” | several pages, shared filters, CSV download, tests with `AppTest` |
| Algorithms | [`taxi_big_o`](https://github.com/NikoriakViktor/python-fundamentals/tree/main/projects/taxi_big_o), [`taxi_search`](https://github.com/NikoriakViktor/python-fundamentals/tree/main/projects/taxi_search), [`taxi_hashing`](https://github.com/NikoriakViktor/python-fundamentals/tree/main/projects/taxi_hashing) | tabs, progress of long experiments, comparing algorithms |
| Modules | [`streamlit_calculator.py`](https://github.com/NikoriakViktor/python-fundamentals/tree/main/projects/calculator) | the same calculator module with a new interface |
| REST API | [`weather_map`](https://github.com/NikoriakViktor/news_hub/tree/main/examples/meteo_api/weather_map) | the interface is only an API client, a weather map |
| FastAPI | [`fastapi_demo/streamlit_demo.py`](https://github.com/NikoriakViktor/news_hub/tree/main/examples/fastapi_demo) | Streamlit calls its own FastAPI |

The first part of this page is the **basics**, without which no app works: running, the rerun model, widgets, layout, state and cache. The second part **goes deeper**: forms, fragments, dialogs, several pages, files, chat, secrets, tests, deployment and [how Streamlit works inside](#internals). Read the second part when you need it. If you are learning Streamlit from scratch, start with the [step-by-step route built on Bistro Analytics](streamlit_zero_to_hero.md).

!!! info "Version"
    The examples were checked with Streamlit **1.67**. `streamlit version` shows your installed version.

---

## The basics

### 1. Your first app and how to run it { #run }

```bash
pip install streamlit
```

The file `hello.py`:

```python
import streamlit as st

st.title("Hello, Streamlit")
name = st.text_input("What is your name?")
if name:
    st.write(f"Nice to see you, {name}!")
```

Run it **not** with `python hello.py`, but like this:

```bash
streamlit run hello.py
# if the streamlit command is not found (common in Windows PowerShell):
python -m streamlit run hello.py
```

Streamlit starts a local web server and opens the browser at `http://localhost:8501`. To stop the server, press `Ctrl+C` in the terminal.

| Command | What for |
|---|---|
| `streamlit run app.py` | run the app |
| `streamlit run app.py --server.port 8502` | another port, if 8501 is busy |
| `streamlit run app.py --server.headless true` | do not open the browser (server, Docker) |
| `streamlit hello` | a built-in demo of what it can do |
| `streamlit version` | the version |
| `streamlit cache clear` | clear the cache on disk |

**Save the file — the page updates.** After you save `app.py`, *Rerun* / *Always rerun* appears in the top right corner. “Always rerun” restarts the app after every save — handy while you write code.

#### A typical mistake: `python app.py`

If you run the file with plain Python, the server does not start, there is no page, and the terminal fills up with warnings:

```text
WARNING streamlit.runtime.scriptrunner_utils.script_run_context: Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
WARNING streamlit.runtime.state.session_state_proxy: Session state does not function when running a script without `streamlit run`
```

Nothing is broken; the script just ran without the Streamlit server (“bare mode”). To make `python app.py` work too, you can add a restart through `streamlit run` at the top of the file (before the rest of the code). `restaurant_dashboard/app.py` does this:

```python
import sys

import streamlit as st
from streamlit import runtime

if __name__ == "__main__" and not runtime.exists():
    from streamlit.web import cli as stcli

    sys.argv = ["streamlit", "run", __file__, *sys.argv[1:]]
    sys.exit(stcli.main())
```

`runtime.exists()` is `True` when the file is already being run by the Streamlit server, so with `streamlit run` this block does nothing.

---

### 2. The main idea: the script reruns from top to bottom { #rerun }

This is the most important thing on the page. Most strange mistakes in Streamlit come from missing this idea.

**Task.** A counter: a `+1` button and a number under it.

```python
import streamlit as st

count = 0
if st.button("+1"):
    count += 1
st.write("Counter:", count)
print("script finished, count =", count)
```

**Result** after three clicks: the page shows `Counter: 1`, and the terminal shows:

```text
script finished, count = 0
script finished, count = 1
script finished, count = 1
script finished, count = 1
```

**Why.** Every action of the user (a click, a filter change, typed text) **reruns the whole file from the first line to the last**. Each run starts with `count = 0`. The button returns `True` only in the run caused by the click, so `count` becomes 1 each time and no more.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph R0["run 1: the page opened"]
        direction LR
        A0["count = 0"] --> B0{"button → False"} --> C0["Counter: 0"]
    end
    subgraph R1["run 2: click"]
        direction LR
        A1["count = 0"] --> B1{"button → True"} --> C1["count = 1<br>Counter: 1"]
    end
    subgraph R2["run 3: another click"]
        direction LR
        A2["count = 0 again"] --> B2{"button → True"} --> C2["count = 1<br>Counter: 1"]
    end
    R0 --> R1 --> R2

    class A0,A1,A2 warning
    class B0,B1,B2 decision
    class C0 step
    class C1 success
    class C2 error
```

**The rule.**

- Ordinary variables live for **one run**. For a value to survive a rerun, use [`st.session_state`](#state).
- A widget returns its **current** value: `st.slider(...)` gives the number on the slider now, `st.button(...)` gives `True` only in the run after the click.
- Because of this, expensive operations (reading a file, calling an API) would run on every click. The [cache](#cache) saves you from that.

The rerun model is also the strongest side of Streamlit: the interface is described as an ordinary top-to-bottom script, without event handlers. That is why in Bistro Analytics the whole dashboard is one “frame” around one call:

```python
data = run_pipeline(ALL_ORDERS, days, times, smoker, size_range, bill_range, sexes)
```

You change a filter → the file reruns → `run_pipeline` gets new arguments → the page is drawn with the new result.

??? question "Check yourself"

    A file has `print("start")` on the first line and `st.slider("Guests", 1, 6)`. How many times is `start` printed if you open the page and move the slider three times?

??? success "Answer"

    Four: once when the page opens and once for each change of the slider.

---

### 3. Output: text, numbers, messages { #output }

#### Text

```python
import streamlit as st

st.title("Bistro Analytics")              # the biggest heading, one per page
st.header("Revenue")                      # a section
st.subheader("By day")                    # a subsection
st.markdown("**Bold**, *italic*, `code`, [link](https://streamlit.io)")
st.caption("A small grey note: data source, explanation")
st.code("total = sum(bills)", language="python")
st.latex(r"\bar{x} = \frac{1}{n}\sum x_i")
st.divider()                              # a horizontal line
st.text("Monospaced text without formatting")
```

#### `st.write` — “show it as best you can”

`st.write` accepts anything and chooses the look itself: a string → Markdown, a dictionary or list → a JSON tree, a `DataFrame` → a table, a Plotly figure → a chart. Separate several arguments with commas:

```python
st.write("Bills:", 244, {"Fri": 2, "Sat": 2})
```

When you need a particular look, an explicit element is better (`st.markdown`, `st.dataframe`, `st.json`). The code is easier to read that way.

**“Magic”.** Streamlit shows an expression that stands on its own line, as if it were wrapped in `st.write`:

```python
import streamlit as st

total = 860.0
total            # will appear on the page
"A string too"   # and this one
```

Handy for a quick check, but in code for other people write `st.write` explicitly.

#### Metrics (KPIs)

```python
import streamlit as st

k1, k2, k3 = st.columns(3)
k1.metric("💰 Revenue", "$4 827", delta="+12%")
k2.metric("🧾 Average bill", "$19.79", delta="-0.4", delta_color="inverse")
k3.metric("📊 Tips", "16.1%", border=True)
```

`delta` draws an arrow with the change: a positive one is green ↑, a negative one is red ↓. `delta_color="inverse"` swaps the colours (when a decrease is good, as with expenses), and `"off"` makes it grey.

#### Messages

```python
import streamlit as st

st.success("Data loaded")
st.info("The filters are in the sidebar")
st.warning("No bills for the selected filters")
st.error("Could not connect to the API")

try:
    1 / 0
except ZeroDivisionError as e:
    st.exception(e)        # a message + traceback on the page
```

---

### 4. Input widgets { #widgets }

A widget is **a function call that returns a value**. The first argument is the label, which also appears above the field.

```python
import streamlit as st

day = st.selectbox("Day", ["Fri", "Sat", "Sun"])
st.write("Chosen:", day)
```

#### What each widget returns

| Widget | Returns | Example |
|---|---|---|
| `st.button` | `True` only in the run after the click | `if st.button("Calculate"): ...` |
| `st.checkbox`, `st.toggle` | `bool` | `st.toggle("Smokers only")` |
| `st.radio`, `st.selectbox` | one item from a list (`None` if `index=None` and nothing is chosen) | `st.selectbox("Shift", ["lunch", "dinner"])` |
| `st.multiselect`, `st.pills(..., selection_mode="multi")` | a `list` of chosen items | `st.multiselect("Day", days, default=days)` |
| `st.segmented_control`, `st.pills` | the chosen option or `None` | `st.segmented_control("View", ["chart", "table"])` |
| `st.slider` | a number; a **tuple** if `value` is a tuple | `st.slider("Guests", 1, 6, (1, 6))` → `(1, 6)` |
| `st.select_slider` | an item (or a pair) from an ordered list | `st.select_slider("Size", ["S", "M", "L"])` |
| `st.number_input` | `int` or `float` | `st.number_input("Quantity", 1, 10, 1)` |
| `st.text_input`, `st.text_area` | `str` | `st.text_input("Password", type="password")` |
| `st.date_input`, `st.time_input` | `datetime.date` / `datetime.time` | `st.date_input("Date")` |
| `st.color_picker` | a string `"#rrggbb"` | `st.color_picker("Colour")` |
| `st.file_uploader` | `UploadedFile` or `None` | see [Files](#files) |
| `st.feedback` | the number of the chosen option or `None` | `st.feedback("stars")` |

Useful parameters of almost all widgets:

| Parameter | What it does |
|---|---|
| `key="f_day"` | the widget's name in `st.session_state`; needed to read or change the value from code |
| `help="..."` | a question-mark tooltip next to the label |
| `disabled=True` | the widget is visible but cannot be changed |
| `label_visibility="collapsed"` | hide the label (you still have to pass it — for accessibility) |
| `format_func=DAY_UA.get` | how to show an option; the option itself is still returned |
| `on_change=func` / `on_click=func` | a callback, see [State](#callbacks) |

`format_func` from Bistro Analytics: the list holds internal codes `"Thur"`, `"Fri"`, and the user sees “Thursday”, “Friday”:

```python
import streamlit as st

DAY_UA = {"Thur": "Thursday", "Fri": "Friday", "Sat": "Saturday", "Sun": "Sunday"}
days = st.multiselect("Day", list(DAY_UA), default=list(DAY_UA), format_func=DAY_UA.get)
st.write(days)      # ['Thur', 'Fri', 'Sat', 'Sun'] — codes, not labels
```

#### Widget traps

**Two identical widgets.** Streamlit tells widgets apart by their type and parameters. Two `st.button("OK")` buttons in one app give an error:

```text
There are multiple `button` elements with the same auto-generated ID.
```

The fix is different `key`s: `st.button("OK", key="save")` and `st.button("OK", key="delete")`.

**`int` and `float` together.** In `number_input` and `slider` all numbers must be of one type:

```python
st.number_input("Price", 0, 10, 0.5)      # error
st.number_input("Price", 0.0, 10.0, 0.5)  # this works
```

```text
All numerical arguments must be of the same type.
`value` has float type.
`min_value` has int type.
`max_value` has int type.
```

---

### 5. Layout: sidebar, columns, tabs { #layout }

Elements appear on the page in the order in which the code runs. Containers let you arrange them differently.

```python
import streamlit as st

st.set_page_config(page_title="Bistro Analytics", page_icon="🍽️", layout="wide")

with st.sidebar:                          # a sidebar on the left
    st.header("Filters")
    days = st.multiselect("Day", ["Fri", "Sat", "Sun"], default=["Fri", "Sat", "Sun"])

left, right = st.columns([7, 5])          # two columns, widths 7 : 5
with left:
    st.subheader("Revenue by day")
with right:
    st.subheader("Lunch or dinner")

tab_chart, tab_table = st.tabs(["📈 Chart", "📋 Table"])
with tab_chart:
    st.write("a chart here")
with tab_table:
    st.write("a table here")

with st.expander("How it works"):          # a collapsed block
    st.write("An explanation that not everyone needs")
```

Two equivalent ways to put an element into a container:

```python
with st.sidebar:            # 1) a with block — for several elements
    st.header("Filters")

st.sidebar.header("Filters")    # 2) a container method — for one element
k1, k2 = st.columns(2)
k1.metric("Revenue", "$4 827") # this is how KPIs are made in Bistro Analytics
```

| Container | What it is |
|---|---|
| `st.set_page_config(layout="wide")` | the page takes the full window width (by default it is a narrow centred column) |
| `st.sidebar` | a side panel that can be collapsed |
| `st.columns(3)` / `st.columns([2, 1])` | columns: a count or width proportions; `gap`, `border=True`, `vertical_alignment` |
| `st.tabs([...])` | tabs; the code of **all** tabs runs every time, only one is visible |
| `st.expander("...")` | a collapsed block, `expanded=True` — open from the start |
| `st.popover("...")` | a button that opens a small window over the page |
| `st.container(border=True)` | a group of elements, a frame; `height=300` — with scrolling |
| `st.empty()` | a place for **one** element that can be replaced ([example](#progress)) |

Columns can be nested, but a grid is easier to read as several rows of `st.columns` one under another. That is how the three rows of charts in Bistro Analytics are made.

---

### 6. Data and charts { #data }

#### Tables

```python
import pandas as pd
import streamlit as st

df = pd.DataFrame({
    "Day": ["Fri", "Sat", "Sun"],
    "Revenue": [860.0, 1740.0, 450.0],
    "Bills": [2, 2, 1],
})

st.dataframe(df, hide_index=True)       # interactive: sorting, search, scrolling
st.table(df)                            # static, all at once
```

`st.dataframe` accepts not only a `DataFrame` but also a list of dictionaries (as in Bistro Analytics, without pandas), a dictionary of lists or a NumPy array.

**Column format** — `column_config`:

```python
import pandas as pd
import streamlit as st

df = pd.DataFrame({"Day": ["Fri", "Sat", "Sun"], "Revenue": [860.0, 1740.0, 450.0], "Share": [0.28, 0.57, 0.15]})

st.dataframe(
    df,
    hide_index=True,
    column_config={
        "Revenue": st.column_config.NumberColumn("Revenue, $", format="$%.2f"),
        "Share": st.column_config.ProgressColumn("Share", min_value=0, max_value=1, format="percent"),
    },
)
```

Other column types: `TextColumn`, `CheckboxColumn`, `SelectboxColumn`, `DateColumn`, `LinkColumn`, `ImageColumn`, `LineChartColumn` (a mini chart in a cell).

**An editable table** — `st.data_editor` returns a changed copy:

```python
import pandas as pd
import streamlit as st

menu = pd.DataFrame({"Dish": ["borscht", "varenyky"], "Price": [120, 95]})
edited = st.data_editor(menu, num_rows="dynamic", hide_index=True)   # dynamic — you can add rows
st.write("Average price:", edited["Price"].mean())
```

#### Built-in charts

The fastest way is one line, from a `DataFrame`:

```python
import pandas as pd
import streamlit as st

df = pd.DataFrame({"day": ["Fri", "Sat", "Sun"], "revenue": [860, 1740, 450], "tips": [80, 190, 0]})

st.bar_chart(df, x="day", y="revenue")
st.line_chart(df, x="day", y=["revenue", "tips"])
st.area_chart(df, x="day", y="tips")
st.scatter_chart(df, x="revenue", y="tips")
```

A map with points uses the columns `lat` / `lon` (or other names through `latitude=`, `longitude=`):

```python
import pandas as pd
import streamlit as st

stations = pd.DataFrame({"lat": [50.45, 49.84, 46.48], "lon": [30.52, 24.03, 30.73], "city": ["Kyiv", "Lviv", "Odesa"]})
st.map(stations, size=5000)
```

#### Plotly, Matplotlib, Altair

When the built-in charts are not enough (labels, your own colours, hover tooltips), build a figure with a library and give it to Streamlit:

```python
import plotly.graph_objects as go
import streamlit as st

fig = go.Figure(go.Bar(x=["Fri", "Sat", "Sun"], y=[860, 1740, 450], marker_color="#2a78d6"))
fig.update_layout(height=300, yaxis_title="Revenue, $")
st.plotly_chart(fig)
```

| Library | Function |
|---|---|
| Plotly | `st.plotly_chart(fig)` |
| Matplotlib / seaborn | `st.pyplot(fig)` — pass the figure `fig` itself, not the `plt` module |
| Altair / Vega-Lite | `st.altair_chart(chart)` / `st.vega_lite_chart(...)` |
| PyDeck (3D maps) | `st.pydeck_chart(deck)` |

!!! warning "`use_container_width` is deprecated"
    Old code may contain `st.plotly_chart(fig, use_container_width=True)`. Streamlit 1.67 prints:

    ```text
    Please replace `use_container_width` with `width`.
    For `use_container_width=True`, use `width='stretch'`. For `use_container_width=False`, use `width='content'`.
    ```

    `width="stretch"` (full width) is now the default for charts and tables, so you can simply remove the parameter.

**Clicking a chart.** `st.plotly_chart(fig, on_select="rerun")` reruns the script after points are selected and returns which points were chosen. So the chart itself becomes a filter.

---

### 7. State: `st.session_state` { #state }

`st.session_state` is a dictionary that **survives reruns**. Each browser tab (session) has its own: two users each see their own state.

**The task from section 2, fixed:**

```python
import streamlit as st

if "count" not in st.session_state:   # create only in the first run
    st.session_state.count = 0

if st.button("+1"):
    st.session_state.count += 1

st.write("Counter:", st.session_state.count)
```

**Result** after three clicks: `Counter: 3`.

You can access it both as an attribute and as a dictionary key: `st.session_state.count` == `st.session_state["count"]`. `in`, `.get()`, `.setdefault()` and `del` work.

```python
st.session_state.setdefault("count", 0)       # shorter than if ... not in
st.session_state.get("user", "guest")           # the value or a fallback
del st.session_state["count"]                  # delete
```

!!! note "Refreshing the page (F5) is a new session"
    `session_state` lives while the tab is open. Reloading the page or restarting the server starts with an empty state. For data that must live longer, you need a file or a database.

#### A widget with a `key` lives in `session_state`

If you give a widget a `key`, its value is in `st.session_state[key]`. So in code you can read the widget's value or **set it in advance**:

```python
import streamlit as st

st.session_state.setdefault("f_size", (1, 6))     # initial value — BEFORE the widget is created
size = st.slider("Guests", 1, 6, key="f_size")
st.write(size, st.session_state.f_size)           # the same value
```

Two rules that follow from the rerun model:

**1. Do not change a widget's value after it has been created** in this run:

```python
name = st.text_input("Name", key="name")
st.session_state.name = "Olena"        # error
```

```text
StreamlitWidgetAlreadyInstantiatedError: `st.session_state['name']` cannot be modified after the widget with that key is instantiated. Assign `st.session_state['name']` before creating the widget, or update it from an `on_change` or `on_click` callback, which runs before the widget is instantiated.
```

You can change it before the widget is created, or in a callback.

**2. Set the initial value in one place.** If the value is both in `session_state` and in `default=` / `value=`, `session_state` wins, and a warning appears in the terminal:

```text
The widget with key "days" was created with a default value but also had its value set via the Session State API.
```

That is why in Bistro Analytics all initial values are collected in the `DEFAULTS` dictionary, and widgets are created without `default=`.

#### Callbacks: `on_click` and `on_change` { #callbacks }

A callback is a function that Streamlit calls **before** the next rerun of the script. So in a callback you can change widget values. The “Reset filters” button from Bistro Analytics:

```python
import streamlit as st

DEFAULTS = {"f_day": ["Fri", "Sat"], "f_size": (1, 6)}


def reset_filters():
    print("  callback reset_filters")
    for key, value in DEFAULTS.items():
        st.session_state[key] = value


for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)

days = st.multiselect("Day", ["Thur", "Fri", "Sat", "Sun"], key="f_day")
size = st.slider("Guests", 1, 6, key="f_size")
st.button("Reset", on_click=reset_filters)
print("  script: days =", days, "size =", size)
```

**Result** in the terminal: we opened the page, chose “Sun” and 2–3 guests, and pressed “Reset”:

```text
  script: days = ['Fri', 'Sat'] size = (1, 6)
  script: days = ['Sun'] size = (2, 3)
  callback reset_filters
  script: days = ['Fri', 'Sat'] size = (1, 6)
```

The callback ran **before** the rerun, so the new run created the widgets with the reset values straight away. Arguments for a callback go through `args=(...)` and `kwargs={...}`: `st.button("Delete", on_click=delete_item, args=(item_id,))`.

```mermaid
sequenceDiagram
    participant U as User
    participant S as Streamlit
    participant C as reset_filters()
    participant A as app.py

    U->>S: click “Reset”
    S->>C: the callback first
    C->>S: session_state[f_day] = DEFAULTS
    S->>A: rerun from top to bottom
    A->>S: multiselect reads f_day → ['Fri', 'Sat']
    S->>U: a page with the filters reset
```

??? question "Check yourself"

    Why can't you simply call `reset_filters` like this: `if st.button("Reset"): reset_filters()` — after the lines that create the widgets?

??? success "Answer"

    `if st.button(...)` runs **after** `multiselect` and `slider` have already been created in this run. Changing `st.session_state["f_day"]` at this point gives `StreamlitWidgetAlreadyInstantiatedError`. A callback runs before the rerun, when the widgets do not exist yet.

---

### 8. Caching: `st.cache_data` and `st.cache_resource` { #cache }

To understand `@st.cache_data` and `@st.cache_resource`, first go over [Python decorators](https://nikoriak.dev/python-fundamentals/en/03_functions/05_decorators/). Then use the cache in a real example in the [step-by-step Streamlit dashboard](../dashboards/streamlit_03_cache.md#step-3).

The script reruns on every click. Without a cache, every click would read the file, call the API or connect to the database again.

```python
import streamlit as st


@st.cache_data
def load_data():
    print("  load_data: reading data")
    return [1, 2, 3]


@st.cache_resource
def get_conn():
    print("  get_conn: opening a connection")
    return {"opened": True}


a = load_data()
a.append(99)                 # we change the list we got
b = load_data()
st.write("cache_data second call:", b)

c1 = get_conn()
c2 = get_conn()
st.write("cache_resource the same object:", c1 is c2)
```

**Result.** The first run prints both lines in the terminal, later runs print nothing: the functions are not executed any more, the result comes from the cache. On the page:

```text
cache_data second call: [1, 2, 3]
cache_resource the same object: True
```

`a.append(99)` did not spoil the cache: `cache_data` returns a **copy** every time. `cache_resource` returns **the same object** — one for all users.

| | `st.cache_data` | `st.cache_resource` |
|---|---|---|
| What for | **data**: the result of reading a CSV, an API request, calculations | **resources**: a database connection, an API client, an ML model |
| What it returns | a copy (the result is serialized with pickle) | the same object |
| You changed the result | the cache is not harmed | you changed it for **all** users |
| Example | `cached_orders()` in Bistro Analytics | an API client, a loaded ML model |

The cache is tied to the **arguments**: `load_city("Kyiv")` and `load_city("Lviv")` are two different entries. So a cached function should depend only on its arguments, like a pure function.

```python
import streamlit as st


@st.cache_data(ttl="10m", max_entries=50, show_spinner="Loading the weather…")
def fetch_weather(city: str) -> dict:
    ...                                  # an API request


@st.cache_data
def query(_conn, sql: str):              # an argument with _ is not part of the cache key
    ...


fetch_weather.clear()                    # clear the cache of one function
st.cache_data.clear()                    # clear all of cache_data
```

| Parameter | What it does |
|---|---|
| `ttl="10m"` / `ttl=3600` | how long an entry lives; for data that changes (weather, exchange rates) |
| `max_entries=50` | how many different arguments to remember |
| `show_spinner="..."` | the text during the first calculation; `False` — no spinner |
| `persist="disk"` | (`cache_data`) keep between server restarts |
| `_argument` | do not hash: connections, clients, large objects that cannot be hashed |

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Q{"What to keep<br>between reruns?"}
    Q -->|"a choice of this user:<br>counter, basket, chat history"| SS["st.session_state"]
    Q -->|"a function result<br>by its arguments"| D{"can it<br>be copied?"}
    D -->|"yes: a table, a list,<br>an API reply"| CD["@st.cache_data"]
    D -->|"no: a connection,<br>a client, a model"| CR["@st.cache_resource"]
    CR --> W["shared by all:<br>do not change it"]

    class Q,D decision
    class SS,CD,CR success
    class W warning
```

---

### 9. Controlling execution: `st.stop` and `st.rerun` { #flow }

`st.stop()` stops the script right here. The rest of the page is not drawn. This is how Bistro Analytics handles an empty filter result:

```python
import streamlit as st

days = st.multiselect("Day", ["Fri", "Sat"], default=[])
if not days:
    st.warning("Choose at least one day")
    st.stop()

st.write("Chosen:", days)      # not executed until something is chosen
```

`st.rerun()` restarts the script immediately. You rarely need it: when the code has changed `session_state` and the page has to be redrawn with the new values at once, for example to close a [dialog](#dialog). Without a condition around `st.rerun()` you get an endless loop.

---

## Going deeper

### 10. Forms: one submit instead of many reruns { #forms }

Every widget change is a rerun. When there are several fields and you need the result only after “Submit” (an order, a sign-up, an API request), put them into a form:

```python
import streamlit as st

st.session_state.setdefault("runs", 0)
st.session_state.runs += 1

with st.form("order"):
    dish = st.text_input("Dish")
    qty = st.number_input("Quantity", 1, 10, 1)
    sent = st.form_submit_button("Order")

st.write("reruns:", st.session_state.runs)
if sent:
    st.success(f"{qty} × {dish}")
```

**Result:** we typed “borscht” and 2 and pressed “Order” — `reruns: 2` (opening + submit) and `2 × borscht`. Typing in the form's fields did not cause reruns.

| Form rule | Details |
|---|---|
| you need `st.form_submit_button` | without it the form cannot be submitted |
| `st.button` inside a form is an error | `` `st.button()` can't be used in an `st.form()`. Use `st.form_submit_button()` instead `` |
| `on_change` only on the submit button | form fields have no callbacks |
| `clear_on_submit=True` | clear the fields after submitting |
| `enter_to_submit=False` | Enter does not submit the form |

---

### 11. Fragments: rerunning only a part of the page { #fragment }

`@st.fragment` marks a function which, when you interact with widgets **inside** it, reruns only itself and not the whole file. Useful when the page is heavy (many charts) and only a small piece changes.

```python
import streamlit as st


@st.fragment
def tip_calculator():
    bill = st.number_input("Bill, $", 0.0, 500.0, 50.0)
    pct = st.slider("Tips, %", 0, 30, 15)
    st.metric("Tips", f"${bill * pct / 100:.2f}")


st.title("Dashboard")       # the heavy part of the page is not recalculated
tip_calculator()            # when you move the slider in the calculator
```

With `@st.fragment(run_every="30s")` the fragment reruns itself every 30 seconds. This way you can update fresh data (weather, a task queue) without clicks.

If a fragment has to change something outside itself, call `st.rerun()` — it reruns the whole app. `st.rerun(scope="fragment")` reruns only the fragment.

---

### 12. Dialogs { #dialog }

`@st.dialog` turns a function into a modal window over the page. The window opens when the function is called:

```python
import streamlit as st


@st.dialog("Delete the bill?")
def confirm_delete(order_id):
    st.write(f"Bill No. {order_id} will be deleted.")
    if st.button("Yes, delete", type="primary"):
        st.session_state.deleted = order_id
        st.rerun()                     # closes the dialog


if st.button("Delete bill No. 7"):
    confirm_delete(7)

if "deleted" in st.session_state:
    st.success(f"Deleted bill No. {st.session_state.deleted}")
```

A dialog behaves like a fragment: a click inside it reruns only the dialog. Only one dialog can be open at a time.

---

### 13. Long operations: spinner, progress, status { #progress }

```python
import time

import streamlit as st

with st.spinner("Calculating…", show_time=True):     # a spinner while the block runs
    time.sleep(1)

bar = st.progress(0, text="Doubling experiment")
for i, n in enumerate([500, 1000, 2000, 4000], start=1):
    time.sleep(0.2)                             # the real work goes here
    bar.progress(i / 4, text=f"n = {n}")

with st.status("Loading data…", expanded=True) as status:
    st.write("Reading the CSV…")
    st.write("Cleaning the data…")
    status.update(label="Done", state="complete", expanded=False)

st.toast("Report saved", icon="✅")             # pops up in a corner for a few seconds
```

`st.empty()` is a place whose content can be **replaced**: each new call on it erases the previous one.

```python
import time

import streamlit as st

slot = st.empty()
for sec in range(3, 0, -1):
    slot.metric("Start in", f"{sec} s")
    time.sleep(1)
slot.success("Off we go!")
```

Progress, status and spinner are visible only while the script is running. If an operation takes minutes, think about a cache, a background process or a task queue, not about a longer spinner.

---

### 14. Several pages { #pages }

The modern way is `st.navigation` + `st.Page` in the main file:

```text
my_app/
├── app.py              ← entry point: navigation + shared elements
└── views/
    ├── overview.py
    └── orders.py
```

```python
# app.py
import streamlit as st

pg = st.navigation([
    st.Page("views/overview.py", title="Overview", icon="📊", default=True),
    st.Page("views/orders.py", title="Bills", icon="🧾"),
])
st.sidebar.caption("shared by all pages")         # runs on every page
pg.run()                                          # run the chosen page
```

```python
# views/orders.py
import streamlit as st

st.title("Bills")
if st.button("To the overview"):
    st.switch_page("views/overview.py")
```

You run it as usual, by the main file: `streamlit run app.py`.

| Tool | What it does |
|---|---|
| `st.Page("file.py")` or `st.Page(function)` | a page from a file or from a function |
| `st.navigation({"Analytics": [...], "Admin": [...]})` | a menu with sections |
| `st.navigation(pages, position="top")` | a menu at the top instead of the sidebar |
| `st.switch_page("views/orders.py")` | switch from code |
| `st.page_link("views/orders.py", label="Bills", icon="🧾")` | a link to a page inside the text |

`session_state` is shared by all pages of one session: a basket chosen on one page is visible on another.

!!! warning "The old scheme: a `pages/` folder"
    Without `st.navigation`, Streamlit builds the menu itself from the files in a `pages/` folder next to the main file (`pages/1_catalog.py`, `pages/2_analyzer.py` — as in the `ecommerce_analytics` project). The trap: any folder called `pages/` next to the entry point becomes a menu, even if it holds helper modules. So put helper code in `views/` or `components/`, and describe pages explicitly with `st.navigation`.

#### Parameters in the address: `st.query_params`

`http://localhost:8501/?day=Sun` → `st.query_params["day"] == "Sun"`. This way you can share a link to a page with a filter already chosen:

```python
import streamlit as st

day = st.query_params.get("day", "Sat")      # read from the address
st.write("day from the address:", day)
st.query_params["day"] = day                 # write to the address
```

---

### 15. Files: upload and download { #files }

```python
import pandas as pd
import streamlit as st

uploaded = st.file_uploader("CSV with bills", type=["csv"])
if uploaded is None:
    st.info("Upload a file to see the analysis")
    st.stop()

df = pd.read_csv(uploaded)           # UploadedFile behaves like an open file
st.dataframe(df.head())

st.download_button(
    "⬇️ Download the report",
    data=df.describe().to_csv(),
    file_name="report.csv",
    mime="text/csv",
)
```

| | |
|---|---|
| `accept_multiple_files=True` | returns a list of files |
| `uploaded.name`, `uploaded.size`, `uploaded.getvalue()` | name, size in bytes, content as `bytes` |
| size limit | 200 MB by default; changed with `server.maxUploadSize` in [config.toml](#config) |
| `st.download_button(data=...)` | a string, `bytes` or an open file |

An uploaded file lives in memory only while it is selected in the widget. To keep it, write it to disk or to a database.

---

### 16. Chat: an interface for a bot { #chat }

```python
import streamlit as st

st.session_state.setdefault("messages", [])

for msg in st.session_state.messages:              # history — in session_state
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

if prompt := st.chat_input("Write a message"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    answer = f"You wrote: {prompt}"                # here you call a model or an API
    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()
```

`st.chat_input` is pinned to the bottom of the page and returns text only in the run after sending (otherwise `None`). Without `session_state` the history would disappear on every rerun. For a streaming model answer there is `st.write_stream(generator)`: the text appears in chunks.

---

### 17. Settings and secrets { #config }

#### `set_page_config`

```python
st.set_page_config(
    page_title="Bistro Analytics",     # the browser tab title
    page_icon="🍽️",
    layout="wide",                     # "centered" by default
    initial_sidebar_state="expanded",  # "collapsed" — the sidebar is folded
)
```

#### `.streamlit/config.toml`

Server and theme settings go in the file `.streamlit/config.toml` next to the app (or in your home folder for all apps):

```toml
[server]
port = 8501
headless = true          # do not open the browser
runOnSave = true         # rerun after the file is saved
maxUploadSize = 50       # MB

[theme]
base = "light"
primaryColor = "#2a78d6"
```

The same parameters can come from the command line (`--server.port 8502`) or from environment variables (`STREAMLIT_SERVER_PORT=8502`).

#### Secrets: `.streamlit/secrets.toml`

API keys and database passwords go not into the code but into `.streamlit/secrets.toml`:

```toml
WEATHER_API_KEY = "abc123"

[db]
host = "localhost"
user = "student"
```

```python
import streamlit as st

api_key = st.secrets["WEATHER_API_KEY"]
db_host = st.secrets.db.host
```

!!! danger "`secrets.toml` goes into `.gitignore`"
    The file with secrets never gets into Git. You put an example, `secrets.toml.example`, with empty values into the repository. On Streamlit Community Cloud you enter secrets in the app settings; in Docker, through environment variables.

---

### 18. Architecture: the interface apart from the logic { #architecture }

The main rule of all Streamlit projects in this book: **a file with `st.` only reads input, calls functions and shows the result**. The logic lives in separate modules without `import streamlit`.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    W["app.py: widgets<br>st.multiselect, st.slider"]
    P["pipeline.py: run_pipeline(...)<br>logic without import streamlit"]
    V["app.py: output<br>st.metric, st.plotly_chart"]
    T["test_pipeline.py<br>checks without a browser"]

    W -->|"arguments"| P
    P -->|"a dictionary of results"| V
    T --> P

    class W,V step
    class P success
    class T decision
```

What this gives you:

- **Tests without a browser.** `pipeline.py` is checked with plain `python test_pipeline.py` or pytest.
- **Another interface without rewriting.** The same logic works in a notebook, a Telegram bot or FastAPI. For example, the [Streamlit weather map](https://github.com/NikoriakViktor/news_hub/tree/main/examples/meteo_api/weather_map) is only one of the clients of its own API.
- **A cache at the border.** `@st.cache_data` wraps the call to the logic in `app.py` (`cached_orders()` → `load_orders()`), and the logic itself knows nothing about Streamlit.

---

### 19. Tests: `AppTest` { #testing }

`streamlit.testing.v1.AppTest` runs an app **without a browser**: you can click widgets from code and check what appeared on the page.

Suppose the counter from [section 7](#state) is in `counter.py`, and the filters with the “Reset” button from the [section about callbacks](#callbacks) are in `filters.py`. A test for pytest:

```python
# test_app.py
from streamlit.testing.v1 import AppTest


def test_counter_survives_reruns():
    at = AppTest.from_file("counter.py").run()
    assert not at.exception                  # the app started without errors

    for _ in range(3):
        at.button[0].click().run()           # a click = a new rerun

    assert at.session_state.count == 3
    assert "3" in at.markdown[0].value


def test_reset_filters():
    at = AppTest.from_file("filters.py").run()
    at.multiselect(key="f_day").set_value(["Sun"]).run()   # a widget can be found by key
    assert at.multiselect(key="f_day").value == ["Sun"]

    at.button[0].click().run()               # “Reset”
    assert at.multiselect(key="f_day").value == ["Fri", "Sat"]
    assert at.slider(key="f_size").value == (1, 6)
```

```bash
pytest test_app.py
```

```text
test_app.py ..                                                     [100%]
2 passed
```

| | |
|---|---|
| `AppTest.from_file("app.py")` / `.from_string(code)` / `.from_function(f)` | create a test of the app |
| `.run()` | run the script (and once more after every action) |
| `at.button[0]`, `at.slider(key="f_size")` | find a widget by order or by `key` |
| `.click()`, `.set_value(...)`, `.input("text")`, `.select(...)` | a user action |
| `at.markdown`, `at.metric`, `at.warning`, `at.exception`, `at.session_state` | what is shown on the page / what is in the state |
| `at.query_params["day"] = "Sun"` | address parameters before a run |
| `at.switch_page("views/orders.py")` | go to another page |

An interface test complements logic tests and does not replace them: most checks go on the functions in `pipeline.py`, and `AppTest` is there to make sure the page starts and the widgets are connected to the logic correctly.

---

### 20. Deployment { #deploy }

#### Streamlit Community Cloud

Free hosting for apps from a GitHub repository:

1. The app is in a repository together with `requirements.txt` (`streamlit`, `plotly`, …).
2. On [share.streamlit.io](https://share.streamlit.io) — *Create app* → repository, branch, path to the file (`app.py`).
3. Secrets go in *Settings → Secrets* (the same TOML format as `secrets.toml`).
4. Every `git push` to the branch updates the app.

#### Docker

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8501
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
```

- `--server.address=0.0.0.0` — listen on all interfaces, otherwise the app in the container is not visible from outside.
- `/_stcore/health` answers `ok` when the server is alive: for `HEALTHCHECK`, Docker Compose, a load balancer.
- Behind nginx you need WebSocket support (`proxy_set_header Upgrade $http_upgrade; proxy_set_header Connection "upgrade";`): the browser and the Streamlit server talk over a WebSocket ([how exactly](#internals)).

---

### 21. How Streamlit works inside { #internals }

You write only Python, but real buttons and tables appear in the browser. Who draws them?

```python
import streamlit as st

st.title("Dashboard")
st.button("Save")
```

Python does **not generate HTML**, as Django templates do (`render(request, "notes.html", context)`). Something else happens:

1. The server runs your script. Each call `st.title`, `st.button` adds a description of an element to the page: type, text, parameters.
2. The description is encoded with **Protocol Buffers** — a compact binary message format — and flies to the browser over a **WebSocket**, a permanent connection at the address `/_stcore/stream`.
3. A **React** app runs in the browser. It receives the description and draws the matching component: a heading, a button.
4. The user clicks a button. React sends the event back to the server over the same WebSocket.
5. The server stores the new widget value and [reruns the script](#rerun) — and everything repeats from step 1.

```mermaid
sequenceDiagram
    participant B as Browser (React)
    participant S as Streamlit server (Starlette + Uvicorn)
    participant A as app.py

    B->>S: open the page, WebSocket /_stcore/stream
    S->>A: run the script
    A-->>S: st.title, st.button — element descriptions
    S-->>B: Protocol Buffers messages
    B->>B: React draws a heading and a button
    B->>S: click “Save” (the widget's new value)
    S->>A: rerun from top to bottom, button → True
    A-->>S: the updated description
    S-->>B: the updated page description
```

| Layer | Technology |
|---|---|
| your code | a Python script |
| web server | [Starlette](https://www.starlette.io/) + [Uvicorn](https://www.uvicorn.org/) (ASGI) — since version 1.57 (April 2026); before that, Tornado |
| connection with the browser | WebSocket `/_stcore/stream`; `/_stcore/health` — a check that the server is alive |
| message format | Protocol Buffers |
| interface in the browser | React + TypeScript; already built and shipped in the `streamlit` package, Node.js is not needed |

Starlette is the same foundation that FastAPI is built on. But Streamlit is **not** built on FastAPI: it is a separate app on a shared foundation.

**What this means in practice:**

- **State lives on the server.** Each browser tab is a separate WebSocket connection and a separate session with its own `session_state`. Refresh the page — a new connection, a new session. A hundred open tabs — a hundred sessions in the server's memory.
- **Code and secrets do not reach the browser.** Only element descriptions and the data you showed yourself go there. So `st.secrets` are safe, and heavy calculations load the server, not the user's computer.
- **A proxy must let WebSockets through.** An ordinary HTTP proxy without `Upgrade` headers gives a page that is “connecting” forever.
- **A broken connection is visible at once**: Streamlit shows “Connecting…” until the WebSocket is restored.

#### Comparison with other ways of making a web interface

| | Where the HTML is built | Link to the server | What runs on a user action | Where in the book |
|---|---|---|---|---|
| Django + templates | on the server (SSR) | an HTTP request for every page / form | one view function | — |
| FastAPI + a separate frontend | in the browser (CSR) | REST / WebSocket | one endpoint | — |
| Dash (Plotly) | in the browser, React | HTTP | a particular callback tied to a widget | [Data analysis with pandas](../intro_pandas.md) |
| **Streamlit** | in the browser, React | WebSocket | **the whole script** from top to bottom (`@st.fragment` — only a part) | this page |

The main difference from Dash: in Dash you state explicitly which callback updates which chart, while Streamlit simply runs the script again. Streamlit code is simpler and reads from top to bottom, but without the [cache](#cache) and [fragments](#fragment) a big app recalculates things it does not need to.

---

## Typical mistakes

| Symptom | Cause | Fix |
|---|---|---|
| `missing ScriptRunContext!`, the page did not open | running `python app.py` | `streamlit run app.py` or a [restart inside the file](#run) |
| `streamlit: command not found` / “not recognized” | the folder with Python scripts is not in `PATH` | `python -m streamlit run app.py` |
| a counter / list “resets” after a click | an ordinary variable lives for one run | [`st.session_state`](#state) |
| the page lags on every click | a file / API / model is loaded every time | [`@st.cache_data` / `@st.cache_resource`](#cache) |
| `multiple ... elements with the same auto-generated ID` | two identical widgets | different `key=` |
| `StreamlitWidgetAlreadyInstantiatedError` | you change `session_state[key]` after the widget was created | in a [callback](#callbacks) or before the widget is created |
| the warning `created with a default value but also had its value set via the Session State API` | the value is both in `default=` and in `session_state` | one source: [`DEFAULTS` + `setdefault`](#state) |
| `All numerical arguments must be of the same type` | `int` and `float` in one widget | `0.0, 10.0, 0.5` |
| `` `st.button()` can't be used in an `st.form()` `` | a button in a form | `st.form_submit_button` |
| a change to a cached object is visible to all users | the result of `cache_resource` was changed | do not change a resource; for data use `cache_data` |
| `Please replace use_container_width with width` | a deprecated parameter | remove the parameter (`width="stretch"` is the default) |
| extra pages appeared in the menu | a `pages/` folder next to the main file | rename it to `views/`, define pages with [`st.navigation`](#pages) |
| the page does not open in Docker | the server listens only on `localhost` | `--server.address=0.0.0.0` |

## Cheat sheet

These are separate examples. Pick the call you need. Running them in sequence would stop at `st.stop()`.

```python
import streamlit as st

st.set_page_config(page_title="App", layout="wide")   # page settings

# output
st.title("…"); st.header("…"); st.markdown("**…**"); st.caption("…")
st.write(будь_що); st.metric("KPI", "42", delta="+3")   # будь_що means "anything"
st.success("…"); st.warning("…"); st.error("…")

# input: a widget = a function that returns a value
x = st.slider("Number", 0, 10, 5, key="x")
days = st.multiselect("Day", options, default=options)
if st.button("Calculate", on_click=callback): ...

# layout
with st.sidebar: ...
left, right = st.columns([2, 1])
tab1, tab2 = st.tabs(["A", "B"])
with st.expander("Details"): ...

# data and charts
st.dataframe(df, hide_index=True); st.bar_chart(df, x="a", y="b"); st.plotly_chart(fig)

# state and cache
st.session_state.setdefault("count", 0)
@st.cache_data(ttl="10m")       # data — a copy for each caller
def load_data():
    ...

@st.cache_resource              # a resource — one for all
def open_connection():
    ...


# execution flow
st.stop(); st.rerun()
with st.form("f"): ...; st.form_submit_button("OK")
@st.fragment                    # rerun only the function
def draw_panel():
    ...

@st.dialog("Title")             # a modal window
def ask_user():
    ...


# several pages
pg = st.navigation([st.Page("views/a.py"), st.Page("views/b.py")]); pg.run()
```

```text
streamlit run app.py                       python -m streamlit run app.py
streamlit run app.py --server.port 8502    streamlit cache clear
```

## Roadmap: from your first script to a web app { #roadmap }

The best way to learn Streamlit from scratch is not by the sections of this page but on one project. The page [Streamlit from zero: we build Bistro Analytics](streamlit_zero_to_hero.md) takes you through 12 steps: from `streamlit run` with one title to a dashboard with filters, charts, several pages, tests and Docker. Each step is a separate working file in the `streamlit-restaurant-dashboard` repository and one topic from here:

| Step | Topic | Reference section |
|---|---|---|
| 1 | running | [1](#run) |
| 2 | **the rerun model** | [2](#rerun), [21](#internals) |
| 3 | output: KPIs | [3](#output) |
| 4 | widgets: filters | [4](#widgets) |
| 5 | layout | [5](#layout) |
| 6 | data and charts | [6](#data) |
| 7 | **state**: “Reset filters” | [7](#state) |
| 8 | **cache** | [8](#cache) |
| 9 | forms and files | [10](#forms), [15](#files) |
| 10 | several pages | [14](#pages) |
| 11 | architecture: the full `app.py` | [18](#architecture) |
| 12 | tests and Docker | [19](#testing), [20](#deploy) |

## Documentation and resources

**Must read:** [how an app runs](https://docs.streamlit.io/develop/concepts/architecture), [Session State](https://docs.streamlit.io/develop/concepts/architecture/session-state), [caching](https://docs.streamlit.io/develop/concepts/architecture/caching).

| Resource | What is there |
|---|---|
| [Streamlit documentation](https://docs.streamlit.io/) | all the official documentation |
| [Get started](https://docs.streamlit.io/get-started) | installation and [basic concepts](https://docs.streamlit.io/get-started/fundamentals/main-concepts) |
| [30 Days of Streamlit](https://github.com/streamlit/30days) | a free practical course: one task for each day |
| [Tutorials](https://docs.streamlit.io/develop/tutorials) | building apps step by step |
| [API Reference](https://docs.streamlit.io/develop/api-reference) | all functions with parameters |
| [Cheat sheet](https://docs.streamlit.io/develop/quick-reference/cheat-sheet) | all the main commands on one page |
| [Gallery](https://streamlit.io/gallery) | ready-made apps with code |
| [Components](https://streamlit.io/components) | extra components from the community |
| [Community Cloud](https://streamlit.io/cloud) | free deployment from GitHub |
| [GitHub: streamlit/streamlit](https://github.com/streamlit/streamlit) | source code: the [Python part](https://github.com/streamlit/streamlit/tree/develop/lib/streamlit), the [React frontend](https://github.com/streamlit/streamlit/tree/develop/frontend) |

**Separate topics:**

- [Client-server architecture](https://docs.streamlit.io/develop/concepts/architecture/architecture), [running an app](https://docs.streamlit.io/develop/concepts/architecture/run-your-app), [widget behaviour](https://docs.streamlit.io/develop/concepts/architecture/widget-behavior)
- [Forms](https://docs.streamlit.io/develop/concepts/architecture/forms), [fragments](https://docs.streamlit.io/develop/concepts/architecture/fragments), [multipage apps](https://docs.streamlit.io/develop/concepts/multipage-apps)
- [Testing apps (`AppTest`)](https://docs.streamlit.io/develop/concepts/app-testing), [configuration](https://docs.streamlit.io/develop/concepts/configuration), [secrets](https://docs.streamlit.io/develop/concepts/connections/secrets-management)
- [Deploying to Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud), [Docker](https://docs.streamlit.io/deploy/tutorials/docker)
