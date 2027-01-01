# Dash State and Input. Update on a button click

Lesson 6/12 · [Setup](dash.md#setup) · [Project files](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

From the project directory run `python step_06_state.py`.

## Step 6. Several inputs, State and a button { #step-6 }

“The callback needs two values. I’ll let either one update the chart.”

Anna moved one end of the slider. The chart changed before she touched the button.

“I promised Marta she could take her time choosing years. But if I leave the years out of the function, how will it know them?”

Anna pointed at a draft email.

“Does the message go out when I edit the address?”

“Only when you press Send. So I listen for the button and read the years at that instant.”

“In Dash a change to an **Input** triggers the callback. **State** supplies a current value.”

Solomiia sketched another example. A city name could wait in a search box until someone pressed Search.

“Then why bother with a button?” Anna asked. “What if we just wait until Marta lets go of the slider?”

Solomiia drew a line between two actions on the page. First Marta selects 2022. Then she chooses sugar.

“Halfway through, the chart would still show bread, just for fewer years. That could be the picture she sends to the board.” She crossed out the line. “Letting go tells us she’s finished moving one handle. How would we know she’s finished asking her question?”

“What would count as her signature?”

“The button. Until she presses it, both choices are a draft.”

There are two separate decisions. By default, [RangeSlider](https://dash.plotly.com/dash-core-components/rangeslider) updates `value` when the user releases the handle (`updatemode="mouseup"`). A single drag across eight years can therefore produce just one change to `value`. With `updatemode="drag"`, it can produce several. Whether that change triggers this callback depends on how we connect the property.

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

---

**Try it yourself.** Change the year range twice and click once. Predict when the callback runs and which years it receives.

← [5. Your first Dash callback with Input and Output](dash_05_callback.md) · [7. Chained callbacks and dependent filters in Dash](dash_07_chain.md) →
