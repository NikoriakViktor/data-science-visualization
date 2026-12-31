# Your first Dash callback with Input and Output

Lesson 5/12 · [Setup](dash.md#setup) · [Project files](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

From the project directory run `python step_05_callback.py`.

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

---

**Try it yourself.** Trace a product selection from Dropdown to chart. Identify the input property, function argument and output property.

← [4. Display a Plotly figure in Dash with dcc.Graph](dash_04_graph.md) · [6. Dash State and Input. Update on a button click](dash_06_state.md) →
