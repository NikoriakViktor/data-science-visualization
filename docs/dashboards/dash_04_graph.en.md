# Display a Plotly figure in Dash with dcc.Graph

Lesson 4/12 · [Setup](dash.md#setup) · [Project files](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

From the project directory run `python step_04_figure.py`.

## Step 4. A Plotly chart in `dcc.Graph` { #step-4 }

“I’ve got the chart!” Solomiia showed Anna her notebook.

“Where will Marta see it?”

The space under the heading in the browser was blank.

“I know what to draw. Where do I put it? I already have a figure in my code.”

Anna slipped a photo out of its frame.

“What stays on the wall if you change the picture tomorrow?”

“The frame. I’ll leave a place for the chart on the page and pass the figure into it.”

“In Dash the frame is **`dcc.Graph`**. Its **`figure`** property holds the picture.”

Solomiia decided to try another product. Could she replace the bread line with milk prices and leave the layout alone?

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

---

**Try it yourself.** Change a Plotly figure title and find it in the browser. Distinguish the figure object from the Dash component that displays it.

← [3. Loading CSV data in Dash](dash_03_data.md) · [5. Your first Dash callback with Input and Output](dash_05_callback.md) →
