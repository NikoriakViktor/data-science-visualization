# Chained callbacks and dependent filters in Dash

Lesson 7/12 · [Setup](dash.md#setup) · [Project files](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

From the project directory run `python step_07_chain.py`.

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

---

**Try it yourself.** Switch from bread to oil. Check the available units, selected value and chart label after the callbacks run.

← [6. Dash State and Input. Update on a button click](dash_06_state.md) · [8. Dash KPI cards and CSS](dash_08_kpi.md) →
