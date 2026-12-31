# Dash layout and the component tree

Lesson 2/12 · [Setup](dash.md#setup) · [Project files](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

From the project directory run `python step_02_layout.py`.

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

---

**Try it yourself.** Trace a menu back to its parent container. Find the component by ID and identify the property the app reads.

← [1. Dash and Plotly in 12 lessons. Your first app](dash.md) · [3. Loading CSV data in Dash](dash_03_data.md) →
