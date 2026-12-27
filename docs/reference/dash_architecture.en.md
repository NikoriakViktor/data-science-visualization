# Dash App Structure: Layout, Callbacks and Data Flow

**In short.** Dash combines Flask on the server, React in the browser and Plotly for charts, and you write only Python. The `layout` is a tree of components with an `id`, and a `callback` connects them through `Input`, `Output` and `State`. In a bigger project keep the layout, the callbacks and the data processing in separate folders.

!!! info "Reference guide to the part “Data analysis with pandas”"
    This is the theory for the part [“Data analysis with pandas”](../intro_pandas.md). The file structure here is a general example of a Dash project; the learning app (`dash_api`: `app.py`, `layouts/`, `callbacks/`, `data_utils/`) is explained on the page [“Data analysis with pandas”](../intro_pandas.md#architecture).

> This is not just documentation.
> It is an **architectural way of thinking** that takes you from the level of “I write charts” → to the level of “I build systems”.

---

To use this architecture in practice, open [Dash and Plotly: a dashboard from scratch](../dashboards/dash.md). To understand `@app.callback`, [Python decorators as an architectural tool](https://nikoriak.dev/python-fundamentals/en/03_functions/06_decorators_architecture/) will help.

## Contents

1. [What Dash is](#1-what-dash-is)
2. [How Dash works “under the hood”](#2-how-dash-works-under-the-hood)
3. [Layout (the interface)](#3-layout-the-interface)
4. [Callbacks (the logic)](#4-callbacks-the-logic)
5. [Architecture of a Dash app](#5-architecture-of-a-dash-app)
6. [Tabs and modularity](#6-tabs-and-modularity)
7. [Data flow in Dash](#7-data-flow-in-dash)
8. [Performance and optimization](#8-performance-and-optimization)
9. [Anti-patterns (very important)](#9-anti-patterns-very-important)
10. [Best Practices](#10-best-practices)
11. [The deep architectural level](#11-the-deep-architectural-level)
12. [Conclusion](#12-conclusion)

---

## 1. What Dash is

### A short explanation

Dash is a full web framework from the company Plotly. It lets Python developers create interactive analytical web apps and dashboards without having to learn HTML, CSS or JavaScript.

### How it works

Under the hood, any Dash app is a combination of three powerful technologies. It uses the **Flask** framework as the server backend, the **Plotly** graphing library to build charts, and the **React.js** library to manage interactive components on the frontend.

### The main idea (Python → UI)

Dash hides all the complexity of web technologies from the developer (for example, data serialization, API routing or HTTP requests). You write code in pure Python, and Dash automatically generates the matching HTML and JavaScript markup to show in the browser.

### Architecture diagram

```mermaid
flowchart LR
    A[Python Code] --> B[Dash Engine]
    B --> C1[Flask\nBackend]
    B --> C2[React.js\nFrontend]
    B --> C3[Plotly.js\nVisualization]
    C1 --> D[Browser UI]
    C2 --> D
    C3 --> D
```

---

## 2. How Dash works “under the hood”

### Layout (describing the interface)

The layout is the client side (frontend) of the program. It is defined as a hierarchical tree of components (containers, charts, buttons) that is responsible for how elements look and where they are placed on the page.

### Callback (reactive logic)

This is the server side of the program. Callbacks are Python functions that connect visual elements. Dash calls them automatically when the user interacts with a component (for example, picks a value in a list), and they define how the system reacts.

### How Dash updates the UI

When the user interacts with the interface in the browser, an HTTP request is sent through the web server (and a WSGI server) to the Flask backend. Then the matching Python callback function runs, and the generated response goes back to the browser (through React), updating only the part of the page that is needed, without reloading the whole page.

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant React
    participant Flask
    participant Python

    User->>Browser: interaction (click / select)
    Browser->>React: event
    React->>Flask: HTTP request (JSON)
    Flask->>Python: callback()
    Python->>Flask: result (figure JSON)
    Flask->>React: response
    React->>Browser: update UI (without reload)
```

### Dependency graph

Dash automatically builds a callback graph, which shows the links between all input and output elements, the order in which callbacks run and how long they take.

### A mental model

Imagine that your Dash app is a living organism:

- The **Layout** is its body and sense organs (eyes, ears), which interact with the world.
- The **Callbacks** are its nervous system and brain.

When a sense organ notices a change (`Input`), a signal goes to the brain (a Python function), the brain makes a decision and sends an order to the muscles (`Output`) to act.

---

## 3. Layout (the interface)

### html / dcc components

Dash gives you two key modules for building a layout.

**`dash.html` (HTML)** is the structural foundation. It is the client side of the program. Each class here is a direct Python wrapper around a standard HTML tag. Architecturally, they are responsible for the “skeleton” of the page: placing blocks, paragraphs, spacing and hyperlinks:

| Python class | HTML tag |
|-------------|----------|
| `html.Div`  | `<div>`  |
| `html.H1`   | `<h1>`   |
| `html.P`    | `<p>`    |
| `html.A`    | `<a>`    |

**`dash.dcc` (Dash Core Components)** are the “smart” components. Unlike simple HTML tags, DCC components are complex React elements that hold their own logic for handling events and state:

| Component       | Purpose                             |
|-----------------|-------------------------------------|
| `dcc.Dropdown`  | A drop-down list                    |
| `dcc.Graph`     | Shows Plotly charts                 |
| `dcc.Slider`    | A slider for numeric values         |
| `dcc.Store`     | Caches data in the browser          |
| `dcc.Location`  | Tracks the URL for routing          |

### Layout structure and nesting (composition through `children`)

A layout is built by nesting. The Dash architecture uses the **“Composition”** pattern to build the interface. The base container is usually `html.Div`, which takes a list of other components through the `children` argument. The `children` argument can be a number, a text string, one component or a list of other components.

```mermaid
graph TD
    A["html.Div (root)"] --> B["html.H1 (heading)"]
    A --> C["dcc.Dropdown (list)"]
    A --> D["dcc.Graph (chart)"]
    D --> E["Plotly Figure Object"]
```

### Component IDs (the addressing system and reactivity)

If `children` forms the physical structure of the program, then **`id`** forms its nervous system.

- **A unique address:** every component can have an `id` argument, a text string that is unique across the whole app.
- **A bridge to the backend:** the layout is the client side (frontend), and the logic is the server side (a Flask-based backend). For the server to know which slider the user dragged, or which chart needs updating, it needs identifiers.
- **Reactivity:** it is thanks to the `id` that functions (callbacks) can listen for changes (`Input`) or send new data (`Output`) to a particular element.

> **The main rule:** a component without an `id` is just static decoration (for example, a text heading); a component with an `id` is an active node of the program, ready to interact.

### Example

```python
from dash import dcc, html

app.layout = html.Div(children=[
    html.H1('Data analysis'),

    dcc.Dropdown(
        id='my-dropdown',
        options=[{'label': 'Option 1', 'value': '1'}]
    ),

    dcc.Graph(id='my-graph')
])
```

### Typical mistakes

- **Going over the grid width:** using columns (`dbc.Col`) whose total width is more than 12 units of the Bootstrap grid. This makes Dash move components to a new line and breaks the planned layout.
- **A missing or duplicated ID:** giving the same identifier to different components, or referring to an ID that is not in the Layout.
- **Logic in the layout:** filling `app.layout` with long business logic. The layout file should be a declarative description of the interface. If you write calculations inside `html.Div`, you are making a mistake.

---

## 4. Callbacks (the logic)

### Input / Output / State (managing the data flow)

Dash clearly separates what is the trigger, what is the data and what is the result:

| Type    | Role                                                                                   |
|---------|----------------------------------------------------------------------------------------|
| `Input`  | **The event trigger.** Any change of an `Input` automatically sends an HTTP request to the backend |
| `Output` | **The destination.** The component that receives the result of the function            |
| `State`  | **A silent witness.** Its value is read, but changing it does not start the callback   |

**The architectural limit of `Output`:** one and the same `Output` can by default be updated from only one callback (an exception must be allowed explicitly: `allow_duplicate=True`). This avoids conflicts and race conditions while the interface is being updated.

**The brilliant design of `State`:** imagine you have a text field and a “Send” button. If you make the text field an `Input`, every key press (every letter) will produce a network request to the server and call the function. By making the button an `Input` and the text field a `State`, you tell the system: *“Run the function only when the button is clicked, but when you run it, take the current text from the field”*.

### How a callback works (the magic of decorators and the order of arguments)

A callback uses the `@app.callback` decorator, which wraps an ordinary Python function. When you wrap an ordinary Python function with this decorator, Dash “registers” it in the internal Flask router.

**A critical rule — a strict order of arguments:** your Python function always receives the values in a strictly defined order — **exactly the order in which you listed them in the decorator**. First the function receives the values of all `Input`s, then of all `State`s. The names of the function's arguments mean nothing to the Dash engine; it looks only at the position of each argument.

```
order: Input → State → function args
```

### A callback example

```python
from dash.dependencies import Output, Input, State
from dash.exceptions import PreventUpdate

@app.callback(
    Output('my-graph', 'figure'),
    Input('submit-button', 'n_clicks'),
    State('my-dropdown', 'value')
)
def update_graph(n_clicks, selected_value):
    if not n_clicks or not selected_value:
        raise PreventUpdate  # Stops execution if there is no data

    # Build a chart from selected_value
    fig = create_figure_logic(selected_value)
    return fig
```

### The early-exit pattern (PreventUpdate)

By default, Dash calls all callbacks once when the page is first loaded. If the input data is not selected yet, the function may raise an error or overload the server. To solve this, Dash provides a special exception, `raise PreventUpdate`. If you check for data at the start of the function and raise this exception, Dash quietly stops the function and does not update the `Output`.

### What reactivity is (the dependency graph)

Reactivity means that you do not need to write loops that keep asking elements about their state. Instead, the system works on events (event-driven).

**The callback graph:** when the program starts, Dash analyses all your decorators and builds a map of dependencies (a directed acyclic graph). The system knows exactly: *“A change in drop-down A affects chart B, which in turn is the input data for table C”*.

```mermaid
graph LR
    A[Dropdown A] --> B[Graph B]
    B --> C[Table C]
    D[Slider D] --> B
```

When an event happens, Dash uses React.js to work out instantly which part of the interface has to be redrawn, leaving the rest of the page untouched. You can even see this graph during development by turning on debug mode (the “Callbacks” button in the debugging tools).

### Typical mistakes

- **A callback for a component that does not exist:** the decorator refers to an `id` that you forgot to add to `app.layout`.
- **Circular dependencies:** component A updates component B, and component B updates component A. Dash supports circular callbacks for synchronization, but without checking the context (`callback_context`) this creates an endless loop and errors.
- **Extra recalculations:** by default Dash runs all callbacks when the page is first loaded. If the data is not selected yet, this may raise an exception or overload the server. Use `prevent_initial_call=True` in the decorator, or `raise PreventUpdate` inside the function.

---

## 5. Architecture of a Dash app

As the code grows, writing the whole app in one file, `app.py`, becomes an anti-pattern. If layouts, callbacks and chart-building logic sit in one place, the code turns into an unreadable chaos of thousands of lines that is hard to maintain, test and debug. The logic has to be separated by architecture.

### Recommended structure

```text
my_dash_app/
│
├── app.py                              # Initializes the Dash app, creates the server variable (app.server)
├── index.py                            # Entry point, routing for multi-page apps
│
├── layouts/                            # Folder that describes the interface
│   └── main_layout.py                  # Page layout
│
├── callbacks/                          # Folder with reactive logic (callbacks)
│   └── callbacks.py
│
├── utils/                              # Service modules and data processing
│   ├── dash_reusable_components.py     # Reusable custom components
│   └── figures.py                      # Functions that generate Plotly figure objects
│
├── assets/                             # Static files (CSS styles, images, fonts)
│   └── custom-styles.css
│
└── requirements.txt                    # Dependencies
```

### Modularity diagram

```mermaid
flowchart TD
    A[index.py\nentry point] --> B[app.py\ninitialization]
    A --> C[layouts/\nlayouts]
    A --> D[callbacks/\nlogic]
    D --> E[utils/figures.py\nchart generation]
    D --> F[utils/data.py\ndata processing]
    C --> G[utils/reusable_components.py\nshared components]
```

### The Separation of Concerns principle

Each module is responsible only for its own area:

| File / Folder                 | Responsibility                          |
|-------------------------------|-----------------------------------------|
| `app.py`                      | Server initialization                   |
| `layouts/`                    | Declaring the interface                 |
| `callbacks/`                  | Reactive logic                          |
| `utils/figures.py`            | Building Plotly objects                 |
| `utils/data.py`               | Loading and transforming data           |
| `assets/`                     | CSS, images, fonts                      |

---

## 6. Tabs and modularity

### Why tabs are separate domains

When an app grows, showing all the charts and control panels on one screen becomes impossible and visually overloads the user. Tabs (`dcc.Tabs`, or `dbc.Tabs` from the Dash Bootstrap Components library) let you apply the “divide and conquer” architectural approach.

- **Encapsulating context:** tabs are a handy way to split content into independent panels. So you can show the end user only small, complete parts of a big project (for example, a separate tab with information, a separate workspace with sliders and a separate results table).
- **Less load:** such a split frees valuable space on the screen and saves the user from constantly scrolling the page or looking for the right chart among dozens of others.

```mermaid
graph TD
    App[Dash App] --> Tab1[Tab: Analytics]
    App --> Tab2[Tab: Model]
    App --> Tab3[Tab: Results]
    Tab1 --> T1L[layout_analytics.py]
    Tab2 --> T2L[layout_model.py]
    Tab3 --> T3L[layout_results.py]
```

### How to separate the logic (multi-page routing)

So as not to keep all the code in one giant layout file, professional Dash apps are built on the principle of modularity and multiple pages.

- **A base container (shell):** you create one main layout of the program, which holds the navigation bar and an empty `html.Div` element (a container for the content).
- **A URL listener (`dcc.Location`):** you add a special invisible component, `dcc.Location`, to the main layout. It watches the browser's address bar and tells the system which page or tab the user is on.
- **Dynamic routing:** a separate callback analyses the path attribute (for example, `pathname` from `dcc.Location`). If the path matches the “Analytics” page, the function returns the ready-made independent layout of that page straight into the empty `html.Div`. This lets you create hundreds of pages with just one basic routing function, keeping the code clean and structured.

```mermaid
flowchart LR
    Browser -->|URL: /analytics| Router[dcc.Location\nRouter Callback]
    Router -->|pathname == /analytics| P1[layout_analytics]
    Router -->|pathname == /model| P2[layout_model]
    Router -->|pathname == /results| P3[layout_results]
    P1 --> Container[html.Div\npage-content]
    P2 --> Container
    P3 --> Container
```

### Why you must not write one big callback

One of the strictest architectural limits of Dash is that **each `Output` (a particular property of a component) is by default updated by only one callback**.

Beginners often try to get around this limit by pushing all possible `Input`s (buttons, lists, sliders from the whole app) into one giant callback that controls all the charts at once. This is a serious anti-pattern:

- **Code you cannot control:** as new features are added, such a callback becomes huge and extremely complex. It becomes almost impossible to read, maintain or debug.
- **The solution — decomposing the logic:** instead of writing business logic right inside the callback, use separate helper functions for each particular process or data transformation. The callback itself should stay “thin” — it only receives the triggers (`Input`), calls the matching helper function from another module and returns the ready result to the `Output`. This makes your app's logic modular and reusable.

---

## 7. Data flow in Dash

### How data moves

```mermaid
flowchart LR
    A[Loading Data] --> B[Preprocessing]
    B --> C[User interaction\nInput]
    C --> D[Callback function]
    D --> E[Updated object\nGraph Output]
```

### Where to do the processing

#### ❌ NOT in a callback

Do not read huge datasets directly inside a callback function. A callback is called on every click, so this leads to long response delays and blocks the server for other users.

If you put `pd.read_csv('huge_data.csv')` or a heavy SQL query inside this function, this is what happens:

- Every one-step move of a slider produces a new network request to the server.
- The server (which runs on Flask) has to read a gigabyte file from the hard disk again, or wait for a reply from the database, on every tiny click.
- Since the server's resources are limited, this causes huge delays, and the server simply gets blocked for all other users.

```python
# ❌ BAD — DO NOT DO THIS
@app.callback(Output('graph', 'figure'), Input('dropdown', 'value'))
def update_graph(value):
    df = pd.read_csv("huge_data.csv")  # ❌ read EVERY TIME
    df["date"] = pd.to_datetime(df["date"])  # ❌ processed EVERY TIME
    return px.line(df[df["category"] == value], x="date", y="sales")
```

#### ✅ In separate functions

Heavy operations and data loading should be done at the global level (outside callbacks), before the server starts. A callback should only receive the input filters, make a “light” selection from the already loaded DataFrame and return a chart.

When you write `df = pd.read_csv('data.csv')` outside any function, this DataFrame becomes a global variable. It is loaded into the server's memory (RAM) **only once**, when the app starts. RAM works thousands of times faster than a hard disk.

### The ideal lifecycle (split into phases)

**Phase 1: heavy lifting — the global level (runs once)**

```python
# ✅ Loading Data — once, when the server starts
df = pd.read_csv("data.csv")

# ✅ Preprocessing — once
df["date"] = pd.to_datetime(df["date"])
df_aggregated = df.groupby(["date", "category"]).sum().reset_index()

app = Dash(__name__)
# ... layout definition ...
```

**Phase 2: light exercise — the callback level (runs N times)**

```python
# ✅ CORRECT — light operations inside the callback
@app.callback(Output('graph', 'figure'), Input('dropdown', 'value'))
def update_graph(chosen_value):
    # ✅ A light selection from the already loaded DataFrame
    df_filtered = df_aggregated[df_aggregated["category"].isin(chosen_value)]
    
    # ✅ The updated figure object
    fig = px.line(df_filtered, x="date", y="sales")
    return fig
```

---

## 8. Performance and optimization

### Caching with dcc.Store

To avoid repeated heavy queries and to cache data in the user's session, Dash uses the `dcc.Store` component. It lets you quietly keep intermediate calculated data (JSON or dictionaries) right in the memory of a particular user's web browser (from 2 to 10 MB). This lets you pass data between different callbacks extremely quickly, without recalculating.

```mermaid
flowchart LR
    A[Server / DB] -->|heavy query\nonce| B["dcc.Store\n(browser memory)"]
    B -->|fast, no server| C[Graph callback]
    B -->|fast, no server| D[Table callback]
    B -->|fast, no server| E[Stats callback]
```

### Why dcc.Store solves the problem of personalized data

There is a strict rule: **never change a global DataFrame inside a `callback`**. A global variable is shared by all users, so if one client changes it, the data breaks for another.

To solve this problem:

1. You create a separate `callback` that fetches fresh data asynchronously.
2. The data is converted to JSON (`df.to_dict("records")`).
3. The JSON is saved in `dcc.Store` — right in the browser of a particular user.
4. Other callbacks take the data from `dcc.Store` (through `State` or `Input`) without loading the server.

### Avoiding repeated calculations

- Always load data and do large transformations (merging, cleaning) only once, outside callback functions.
- Process data in portions. If you have one massive general file, split it at start-up into smaller, specific DataFrames that are easier and faster to work with inside a particular callback.

---

## 9. Anti-patterns (very important)

### ❌ Global callbacks (changing state)

Changing global variables inside callbacks. By default Dash runs multi-threaded (through Flask) and serves different users, so if one user modifies a global DataFrame, another user's session may break. Keep session state in `dcc.Store` or `State`.

```python
# ❌ DANGEROUS — global state is mutated in a callback
df_global = pd.read_csv("data.csv")

@app.callback(...)
def callback(value):
    df_global["new_col"] = df_global["col"] * 2  # ❌ will break another user!
    return fig
```

### ❌ Merging all data into one dataframe (inside the interaction logic)

Loading an entire file into the callback's memory and processing it there. The anti-pattern is loading all columns, even the ones that are not used. It wastes memory. The right way is to create sub-DataFrames that contain only the columns needed for a particular chart.

### ❌ Logic in the layout

Filling `app.layout` with long business logic. The layout file should be a declarative description of the interface. If you write calculations inside `html.Div`, you are making a mistake.

### ❌ One big callback

Pushing all the program's `Input`s into one giant callback that controls all the charts at once. As new features are added, such a callback becomes huge and extremely hard to read and maintain.

### ❌ Duplicated code

Creating dozens of identical buttons or charts by hand again and again in `app.py`. Instead, you should:

- Create reusable components (wrapper functions) in the `dash_reusable_components.py` module.
- Use pattern-matching callbacks (with the `MATCH` parameter), which let you control an endless number of dynamic components with one callback.

---

## 10. Best Practices

### How to write clean Dash

- Refactor the logic: move the generation of layouts, charts and custom elements into the `utils/` folder.
- Use auto-formatting tools (for example, Black) so that the code stays readable, especially in nested layout structures.
- Block the initial runs of callbacks with `prevent_initial_call=True`, or `raise PreventUpdate` inside the function when the input data is `None`.

```python
# ✅ prevent_initial_call at the decorator level
@app.callback(
    Output('graph', 'figure'),
    Input('dropdown', 'value'),
    prevent_initial_call=True  # ✅ does not run on page load
)
def update(value):
    ...
```

### How to scale

- Move to a multi-page architecture with `dcc.Location` and `dcc.Link` instead of “cramming” everything onto one screen.
- Use dictionaries as IDs (`{'type': 'chart', 'index': MATCH}`) to create dynamic interfaces where the user can add elements “on the fly”.
- Put `dcc.Loading` (spinners) around heavy charts to tell the user that data is loading.

```python
# ✅ dcc.Loading — shows a spinner during the calculation
dcc.Loading(
    id="loading",
    type="circle",
    children=dcc.Graph(id='heavy-graph')
)
```

### How to think like an architect

- Separate getting the data from visualizing it.
- Always analyse “wide” data and turn it into the “long” (tidy) format with Pandas *before* building charts. Plotly Express works perfectly with the long format.
- Use WSGI servers such as Gunicorn to scale your deployment in production.

---

## 11. The deep architectural level

### Architectural pattern: Single-Page Application (SPA)

From the architectural point of view, Dash implements the **Single-Page Application (SPA)** pattern. Instead of making the developer write separate layers for the database, the server API and the client interface, Dash takes on the role of system integrator itself.

### Flask (the backend and an invisible API)

Your Python code does not run in the browser. Under the hood of the `app` object works a classic, reliable web server, **Flask**.

- **What it does:** when you start Dash, Flask begins listening on the given port (usually 8050) and acts as a WSGI server that handles HTTP requests.
- **The magic of abstraction:** in traditional web programming you would have to write routes for every request yourself and process data formats by hand. Dash hides this complexity: it automatically generates invisible REST API endpoints for each of your `callback` functions.

### React.js (the frontend and state management)

The browser does not understand Python — it understands only HTML, CSS and JavaScript. This is where **React.js** comes in.

- **What it does:** when you describe the interface with the `dash.html` module (for example, `html.Div` or `html.H1`), Dash takes these Python objects and **serializes** them into JSON.
- **The magic of abstraction:** on the client side React.js receives this JSON and builds a virtual DOM tree from it “on the fly”, turning it into real HTML tags in the browser. React also acts as a “listener”: it records every action of the user (for example, choosing an item in a drop-down list) and prepares the data to send back to the server.

### Plotly.js (the graphics engine)

The charts themselves are drawn with the **Plotly.js** library, which in turn is built on top of a powerful data-driven document tool, **D3.js** (Data-Driven Documents).

- **What it does:** when the server returns a figure object, Plotly.js renders it in the browser using SVG or WebGL, which gives scaling, hover and interactivity.

### The full cycle of network interaction

Let's follow the path of one user click (for example, changing a value on a slider):

```mermaid
sequenceDiagram
    participant User
    participant React
    participant Flask
    participant Python

    User->>React: 1. moves the slider
    Note over React: React records the new value
    React->>Flask: 2. AJAX HTTP request (JSON packet)
    Note over Flask: Flask receives and deserializes
    Flask->>Python: 3. passes arguments to callback()
    Note over Python: business logic runs\nPandas filtering → Plotly figure
    Python->>Flask: 4. returns the figure object
    Flask->>React: 5. HTTP response (JSON)
    Note over React: React + Plotly.js update\nONLY the chart on the screen
    React->>User: 6. updated UI (no reload)
```

### The architectural conclusion about the network

Dash frees a data specialist from having to be a full-stack developer by hiding the complex processes of serialization and HTTP communication. However, as an architect you must always remember the **“bottleneck”** of this system — the network.

Since JSON packets fly between the frontend and the backend, **never pass raw gigabyte DataFrames through a `callback`**; do heavy filtering on the backend and return to the browser only light aggregated results or the coordinates for a chart.

---

## 12. Conclusion

### How a Dash developer thinks

The thinking of a Dash developer combines declarative design (through the Layout) with reactive logic (through Callbacks). Good architecture is based on modularity: layouts should be separated from chart-building logic and data manipulation. If you avoid complex operations inside callbacks and cache the session in `dcc.Store`, you can create productive, scalable and reliable analytical programs that handle large data flows.

### The three pillars of Dash

| Component  | Role               | Analogy              |
|------------|--------------------|----------------------|
| **Layout** | Declaring the UI   | The organism's body  |
| **Callback** | Reactive logic   | The nervous system   |
| **Data**   | The source of truth | The organism's blood |

### An architectural way of thinking

```mermaid
flowchart TD
    Data[Data\nsource of truth] --> Processing[Preprocessing\nglobal level]
    Processing --> Store["dcc.Store\nbrowser cache"]
    Store --> Callback[Callback\nlight filtering]
    Callback --> UI[UI Output\ncharts / tables]
    UI --> Interaction[User\ninteraction]
    Interaction --> Callback
```

### If you have understood this

> You are no longer just a **Dash user**.
> You think like a **data flow system architect**.

---

### The next level (for deeper study)

If you want to go further:

- **Pattern-Matching Callbacks** (`MATCH`, `ALL`) — dynamic control of an endless number of components
- **State management** — synchronizing state, as in React
- **Integration with PostGIS + FastAPI** — a production architecture for geospatial data
- **Gunicorn + Docker** — scalable deployment of Dash in production
