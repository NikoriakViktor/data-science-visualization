# Plotly Dash Example: a Dashboard with Clickable Charts

**In short.** To make a chart in Dash work as a button, connect a callback to the `clickData` of `dcc.Graph`: it receives the point that was clicked and shows its details. Here are 10 steps, each adds one thing: from the first number on the page to the click, your own CSV, tests and a container.

!!! note "📖 The story · a chart you can press"
    Iryna, the owner of the “Smachno” cafe, opens the dashboard that Anna built with Streamlit every morning. Today she tapped the “Friday” bar on the chart. Nothing happened. She tapped again. “Anna, why can't I press it? I want to see what happened *on Friday*.”

    Anna is used to charts that only show an answer. Iryna sees a button. And she is right: what else would you press, if not the thing that surprised you?

> **The main question of this chapter** (Iryna asks): “Can I press what surprised me and see at once what is inside?”

**Why Dash.** In the [Streamlit version](streamlit_zero_to_hero.md) every action runs the whole script from top to bottom. In Dash an action calls only the functions that subscribe to it, and a chart can report what was pressed. Streamlit can handle a click on a chart too, but here we want something else: to see the same screen built on a different model.

**What is ready.** The file `pipeline.py` comes from the Streamlit version without a single change: `load_orders()`, `enrich_all()`, `calc_kpis()`, `group_by_day()`. The data is the same too: 244 bills of one restaurant from the open `tips` dataset. Anna changes only the screen. The labels in the code are in Ukrainian, because Iryna reads them.

![The finished dashboard: a click on Friday shows its 19 bills](img/dash_steps/dash_bistro_final.png)

## The ladder { #growth }

Each step adds one thing. And each one starts from what the previous step could not do.

| Step | What the page can do | What is missing |
|---|---|---|
| [1](#step-1) | opens and sees the data | one number, not an answer |
| [2](#step-2) | shows KPIs and a chart | nothing can be chosen |
| [3](#step-3) | reacts to the choice of days | a change redraws everything |
| [4](#step-4) | each action updates only its own part | the chart cannot be pressed |
| [5](#step-5) | a click on a day opens its bills | no way back to all days |
| [6](#step-6) | the choice can be cancelled | the bills are not Iryna's |
| [7](#step-7) | accepts her own CSV | the parts are spread over seven files |
| [8](#step-8) | one app, one report | checked only by hand |
| [9](#step-9) | tests in a second | works only on Anna's laptop |
| [10](#step-10) | lives in a container | what comes next is up to you |

## Setup { #setup }

The code of every step is in the [`projects/dash_bistro/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bistro) folder.

```bash
git clone https://github.com/NikoriakViktor/data-science-visualization.git
cd data-science-visualization/projects/dash_bistro
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

---

## Step 1. The first page { #step-1 }

Anna starts as she did with Streamlit: what is the least that must appear in the browser to show that everything works together?

```python
# step_01_run.py
from dash import Dash, html

from pipeline import load_orders

orders = load_orders()

app = Dash(__name__)
app.layout = html.Div([
    html.H1("Bistro Analytics"),
    html.P(f"Чеків у базі: {len(orders)}"),
])

if __name__ == "__main__":
    app.run(debug=True)
```

```bash
python step_01_run.py
```

**Result:** at `http://127.0.0.1:8050` there is a title and the line `Чеків у базі: 244` (“Bills in the database: 244”).

![Step 1: the title and the number of bills](img/dash_steps/step_01_run.png)

**How it works.** A Dash app is started with plain `python`, because the file starts the server itself: `app.run()`. The page is a **value**: a tree of objects stored in `app.layout`. `html.H1` stands for the `<h1>` tag, `html.Div` for a container.

`debug=True` reloads the page after you save the file and shows errors right in the browser. On a real server it is switched off ([step 10](#step-10)).

**Growth point.** The page opens, but the number 244 tells Iryna nothing. She asks how much they earned.

---

## Step 2. Layout: numbers and a chart { #step-2 }

`calc_kpis()` already counts the numbers and `group_by_day()` the totals by day. Only the look is missing. Anna puts it into two small files: `components.py` (cards) and `figures.py` (charts).

```python
# step_02_layout.py
rich = enrich_all(load_orders())

app = Dash(__name__)
app.layout = html.Div([
    html.H1("Bistro Analytics"),
    html.Div(kpi_cards(calc_kpis(rich)), className="kpis"),
    dcc.Graph(figure=day_figure(group_by_day(rich))),
])
```

![Step 2: four cards and bars by day](img/dash_steps/step_02_layout.png)

**How it works.** `dcc.Graph` shows any Plotly figure. `day_figure()` returns such a figure from a list of dictionaries and calculates nothing itself. It colours the tallest bar and leaves the rest grey, so the eye finds Saturday at once.

```python
# figures.py, inside day_figure()
rows = sorted(by_day, key=lambda r: r[metric], reverse=True)
accent = selected or (rows[0]["day"] if rows else None)
fig = go.Figure(go.Bar(
    x=[r["day_ua"] for r in rows],
    y=[r[metric] for r in rows],
    customdata=[r["day"] for r in rows],          # код дня: він повернеться з кліком
    marker_color=[ACCENT if r["day"] == accent else GREY for r in rows],
))
```

Do not worry about `customdata` yet: here Anna left herself a hint for [step 5](#step-5).

There is no need to link `assets/style.css`: Dash takes everything from the `assets/` folder by itself.

**Growth point.** The screen is nice and still. “And without Thursday?” Iryna asks. To answer, Anna would have to edit the code.

---

## Step 3. The first callback { #step-3 }

In Streamlit Anna would put a widget and write ordinary code below it. Here the page is already built. Who will change it?

🤔 **What do you think:** Iryna removed Thursday from the list. How many times does the line `print("▶ файл виконано")` (“the file has run”) at the top of the file run?

```python
# step_03_callback.py
print("▶ файл виконано")
rich = enrich_all(load_orders())

app = Dash(__name__)
app.layout = html.Div([
    html.H1("Bistro Analytics"),
    dcc.Dropdown(id="days", options=DAY_OPTIONS, value=list(DAY_UA), multi=True),
    html.Div(id="kpis", className="kpis"),
    dcc.Graph(id="by-day"),
])


@app.callback(
    Output("kpis", "children"),
    Output("by-day", "figure"),
    Input("days", "value"),
)
def update(days):
    print("  update:", days)
    chosen = [o for o in rich if o.day in (days or [])]
    return kpi_cards(calc_kpis(chosen)), day_figure(group_by_day(chosen))
```

**Result.** We opened the page and removed Thursday. In the terminal:

```text
▶ файл виконано
  update: ['Thur', 'Fri', 'Sat', 'Sun']
  update: ['Fri', 'Sat', 'Sun']
```

![Step 3: without Thursday](img/dash_steps/step_03_callback.png)

**How it works.** The file ran once, and after the choice only the `update` function ran. The decorator reads like a sentence: “when the `value` of the component `days` changes, call the function and put the results into `children` of `kpis` and `figure` of `by-day`”.

The first call happened on its own, before any action: this is how Dash fills the empty places when the page opens.

!!! tip "Compare with Streamlit"
    At [the same step](streamlit_zero_to_hero.md#step-2) in Streamlit the line “the script has started” was printed after every click, and `load_orders()` read the data each time. Here the reading happened once, and no cache is needed yet.

Why `days or []`? If all the days are removed, the field may return an empty value. Without this detail `o.day in None` fails with a `TypeError`.

**Growth point.** Anna wants to add a switch “revenue / number / average bill” for the chart. If she adds it here, the chart's switch will also recalculate the cards, which it does not concern.

---

## Step 4. Two functions instead of one { #step-4 }

Anna does not ask “what code do I write?” She asks “what depends on what?” The cards depend on the days. The chart depends on the days and on the metric.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    D["days"]:::decision --> K["update_kpis"]:::step --> KP["cards"]:::success
    D --> B["update_by_day"]:::step --> G["chart"]:::success
    M["metric"]:::decision --> B
```

```python
# step_04_graph.py
@app.callback(Output("kpis", "children"), Input("days", "value"))
def update_kpis(days):
    print("  update_kpis")
    return kpi_cards(calc_kpis(choose(days)))


@app.callback(Output("by-day", "figure"), Input("days", "value"), Input("metric", "value"))
def update_by_day(days, metric):
    print("  update_by_day:", metric)
    return day_figure(group_by_day(choose(days)), metric)
```

**Result.** We opened the page and switched the metric to the average bill:

```text
  update_kpis
  update_by_day: revenue
  update_by_day: avg_bill
```

![Step 4: the average bill by day](img/dash_steps/step_04_graph.png)

There is only one third line: nobody touched the cards. And there is an unexpected answer on the screen: Saturday is first by revenue, but Sunday is first by the average bill.

**Rule.** One callback, one result on the screen. Draw the arrows of “what depends on what”, and the code will repeat the drawing. More about the dependency graph is in [Dash architecture](dash_architecture.md).

**Growth point.** Friday's revenue is five times lower than Saturday's. Iryna presses that bar. Silence, just like on the first day.

---

## Step 5. The chart as a button { #step-5 }

So far `Input` listened to lists and switches. What if it listens to the chart itself? `dcc.Graph` has a `clickData` property: after a click the browser puts a description of the pressed point there.

🤔 **What do you think:** what is in `clickData` when the page has just opened and nobody has pressed anything?

```python
# step_05_click.py
def clicked_day(click):
    """clickData → код дня. До першого кліку Dash передає None."""
    return click["points"][0]["customdata"] if click else None


@app.callback(
    Output("by-day", "figure"),
    Output("bills", "figure"),
    Input("by-day", "clickData"),
)
def show_day(click):
    day = clicked_day(click)
    bills = [o.total_bill for o in rich if day in (None, o.day)]
    title = f"{DAY_UA[day] if day else 'Усі дні'}, чеків: {len(bills)}"
    return day_figure(group_by_day(rich), selected=day), bills_figure(bills, title)
```

![Step 5: a click on Friday shows its 19 bills](img/dash_steps/step_05_click.png)

**How it works.** This is where `customdata` from step 2 is needed. The axis says `П'ятниця` (Friday), but in the data the day is called `Fri`. Anna put the code of the day into every bar, and it came back with the click. Without it she would have to translate the name back.

The chart is both an `Input` and an `Output` here: a click changes its own colours. There is no loop, because these are different properties: we listen to `clickData` and change `figure`.

**What Iryna saw.** Friday is weak not because of small bills. There are simply 19 of them against 87 on Saturday. The question changed from “why do they pay little?” to “why do few people come?” That is what the click was for.

**Growth point.** “And how do I get back to all days?” Iryna presses next to the bar, then presses the same bar again. Friday does not let go: `clickData` remembers the last click, and there is no “click on nothing”.

---

## Step 6. The “All days” button { #step-6 }

Anna adds a button and a second function that also writes the chosen day:

```python
@app.callback(Output("day", "data"), Input("by-day", "clickData"))
def select_day(click):
    return click["points"][0]["customdata"] if click else None

@app.callback(Output("day", "data"), Input("reset", "n_clicks"))
def reset_day(_):
    return None
```

The page opens with a red mark, and it says:

```text
Duplicate callback outputs
```

Dash does not let two functions write to one place: if both ran, whose value should stay? So there must be one function, and it has to know **who called it**.

```python
# step_06_reset.py
app.layout = html.Div([
    dcc.Store(id="day"),                              # обраний день; None — усі
    html.H1("Bistro Analytics"),
    html.Button("Усі дні", id="reset"),
    dcc.Graph(id="by-day"),
    dcc.Graph(id="bills"),
])


@app.callback(
    Output("day", "data"),
    Input("by-day", "clickData"),
    Input("reset", "n_clicks"),
    prevent_initial_call=True,
)
def choose_day(click, _):
    if ctx.triggered_id == "reset":
        return None
    return click["points"][0]["customdata"]


@app.callback(Output("by-day", "figure"), Output("bills", "figure"), Input("day", "data"))
def show_day(day):
    bills = [o.total_bill for o in rich if day in (None, o.day)]
    title = f"{DAY_UA[day] if day else 'Усі дні'}, чеків: {len(bills)}"
    return day_figure(group_by_day(rich), selected=day), bills_figure(bills, title)
```

**How it works.** Three new things appeared, and each answers its own question:

- `dcc.Store`: **where does the choice live?** It is an invisible component in the browser. The choice is now separate from the click, and cancelling it is easy: write `None`.
- `ctx.triggered_id`: **who called?** Here it is `"by-day"` or `"reset"`.
- `prevent_initial_call=True`: **should it be called when the page opens?** No: nobody has chosen anything yet.

**A check in the browser:** a click on Friday gives `П'ятниця, чеків: 19`, the button gives `Усі дні, чеків: 244` (“All days, bills: 244”), the same bar again gives `П'ятниця, чеків: 19`.

**Rule.** If several actions change one value, give the value its own place (`Store`) and one function that writes to it. All the others only read.

**Growth point.** Iryna is sure that everything can be pressed. “Now put *my* bills there.”

---

## Step 7. Your own file { #step-7 }

Anna's first idea is to keep the uploaded bills in a module variable, `ORDERS = parse_upload(contents)`. On her laptop it all works.

🤔 **What do you think:** what will Marta Petrivna see if she opens the same site a minute after Iryna?

??? success "Check yourself"

    Iryna's bills. There is one module variable for the whole server, and many visitors. It gets worse: with two processes, as in [step 10](#step-10), only one of them sees the new file, and the dashboard shows now the old numbers, now the new ones.

One person's bills must not reach a neighbour. So they live where the chosen day lives: in a `Store`, that is, in each visitor's browser.

```python
# step_07_upload.py
@app.callback(
    Output("orders", "data"),
    Output("message", "children"),
    Input("upload", "contents"),
    State("upload", "filename"),
    prevent_initial_call=True,
)
def accept_file(contents, filename):
    try:
        orders = parse_upload(contents)
    except ValueError as error:                       # UnicodeDecodeError теж ValueError
        return no_update, f"{filename} не прийнято: {error}"
    return orders, f"{filename}, чеків: {len(orders)}"


@app.callback(Output("kpis", "children"), Input("orders", "data"))
def update_kpis(rows):
    orders = [Order(*row) for row in rows] if rows else demo   # зі сховища повертаються списки
    return kpi_cards(calc_kpis(enrich_all(orders)))
```

**How it works.**

- `State` is a value the function needs but that does **not** call it. A file was uploaded, the function ran and learned its name along the way.
- `no_update` leaves the old value in place. A bad file does not erase the good bills, it only explains what is wrong with it.
- `Store` keeps JSON, so the `Order` tuples come back as plain lists. `Order(*row)` puts them together again.

Anna moved the reading of the file to `uploads.py`, to check it without a browser. First she uploaded a good file with two bills, then a spoiled one. The second message says “not accepted: line 3: could not read the numbers”:

```text
week.csv, чеків: 2
bad.csv не прийнято: рядок 3: не вдалося прочитати числа
```

![Step 7: the spoiled file did not erase the previous bills](img/dash_steps/step_07_upload.png)

After the error the $66 from the first file stayed on the screen. And in the next tab, opened by another visitor, there is still $4,828 of demo data.

!!! warning "The limit of this solution"
    The data from the `Store` travels to the server with every call. For hundreds of bills nobody notices, for hundreds of thousands it will be slow. Then the file stays on the server, in a database or storage, and the `Store` keeps only its number.

**Growth point.** The click lives in step 6, the file in step 7, the metric in step 4. Iryna needs one screen, not seven.

---

## Step 8. All together { #step-8 }

There is no new idea in `app.py`, except the report. Anna writes down what depends on what, and only then the code:

| Function | Listens to | Changes |
|---|---|---|
| `accept_file` | the file | the bills, the message |
| `choose_day` | the click, the button, the days, the bills | the chosen day |
| `update_kpis` | the bills, the days | the cards |
| `update_by_day` | the bills, the days, the metric, the chosen day | the chart of days |
| `update_bills` | the bills, the days, the chosen day | the chart of bills |
| `download_report` | the report button | a CSV file |

There is one trap, though. Iryna pressed Friday and then removed Friday from the list of days. The choice would stay on a day that is no longer on the screen, and the second chart would be empty. So a new filter and a new file reset the choice too:

```python
# app.py
def choose_day(click, *_):
    """Клік обирає день; кнопка, новий фільтр і новий файл повертають «усі дні»."""
    return click["points"][0]["customdata"] if ctx.triggered_id == "by-day" else None
```

The report is delivered by `dcc.Download`. The button is an `Input`, while the bills and the days are `State`: otherwise the file would download after every change of the filter.

```python
# app.py
@app.callback(
    Output("download", "data"),
    Input("report", "n_clicks"), State("orders", "data"), State("days", "value"),
    prevent_initial_call=True,
)
def download_report(_, rows, days):
    return {"content": report_csv(group_by_day(choose(rows, days))), "filename": "bistro_report.csv"}
```

```bash
python app.py
```

The beginning of the downloaded `bistro_report.csv` (day, revenue, tips, bills, average bill):

```text
день,виручка,чайові,чеків,середній чек
Субота,1778.4,260.4,87,20.44
Неділя,1627.16,247.39,76,21.41
```

Dash adds the English “4 selected” to the list of days. In `app.py` the `labels` parameter replaces it, and the texts are in `components.py`.

On a phone the cards and the charts stand one under another, because the grid in `style.css` works out how many columns fit.

![The dashboard on a phone screen](img/dash_steps/mobile.png){ width="320" }

**Growth point.** Six functions listen to one another. After every change Anna presses everything by hand. One day she will miss something.

---

## Step 9. Tests without a browser { #step-9 }

🤔 **What do you think:** do you need a browser to check a click on a bar?

A callback is an ordinary function. The decorator only records when to call it. So a test calls it directly:

```python
# tests/test_app.py
def test_saturday_is_the_best_day():
    fig = app.update_by_day(None, DAYS, "revenue", None)
    assert (fig.data[0].x[0], fig.data[0].y[0]) == ("Субота", 1778.4)


def test_click_changes_only_the_day():
    fig = app.update_bills(None, DAYS, "Fri")
    assert fig.layout.title.text == "П'ятниця, чеків: 19"
```

For one function the arguments are not enough: `choose_day` asks `ctx` who called it. The test supplies the answer:

```python
# tests/test_app.py
@pytest.mark.parametrize("source, expected", [("by-day.clickData", "Sat"), ("reset.n_clicks", None), ("days.value", None)])
def test_who_changed_the_day(source, expected):
    context_value.set(AttributeDict(triggered_inputs=[{"prop_id": source}]))
    assert app.choose_day({"points": [{"customdata": "Sat"}]}, 1, DAYS, None) == expected
```

The other tests take care of failures: a file without columns, a word instead of a number, a zero amount, an empty file, no day chosen.

```bash
pip install pytest
pytest -q
```

```text
...................                                                      [100%]
19 passed in 0.56s
```

**What these tests do not see.** Whether the browser really sends `clickData`, and whether the page has fallen apart. For that there is `dash_duo`, which opens Chrome: see the example in [the dashboard for Marta Petrivna](../dashboards/dash.md).

**Growth point.** Everything is checked, but Iryna cannot get a link: the site lives while Anna's laptop is open.

---

## Step 10. A container and a server { #step-10 }

`app.run(debug=True)` is a server for development. It shows the code of an error to anyone who sees it. Real visitors need a different one, for example `gunicorn`. It is given `app.server`, the Flask application inside Dash:

```python
# app.py
server = app.server                                   # його запускає gunicorn
```

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PORT=8050
EXPOSE 8050
CMD ["sh", "-c", "gunicorn app:server --bind 0.0.0.0:${PORT} --workers 2"]
```

```bash
docker build -t bistro-dash .
docker run --rm -p 8050:8050 bistro-dash
```

Remember step 7. There are two processes now (`--workers 2`), and one person's requests go now to one, now to the other. The dashboard does not notice, because no process remembers anything about a visitor: everything comes from the browser.

Any hosting with Docker will run this image. It passes the port in the `PORT` variable.

**Growth point.** The link opens for anyone who has it. For demo data this is good. If the server is going to keep real bills, it needs a login in front of it.

## How the story ended { #solution }

Iryna presses Friday and sees 19 bills. She does not call. Next week there is live music in the cafe on Friday.

One task, two models:

| Question | Streamlit | Dash |
|---|---|---|
| What happens after an action? | the whole script again | only the subscribed functions |
| Where does the choice live? | `st.session_state` on the server | `dcc.Store` in the browser |
| Why a cache? | so as not to read the data each time | the data is read once at the start |
| How to reset the choice? | `on_click` | `Store` and `ctx.triggered_id` |
| When to choose it? | the first screen in one evening | many parts that depend on one another |

And `pipeline.py` is the same in both. That is why Anna changed the library without rewriting a single calculation.

## 🧭 Check your understanding { #check }

**1.** Why does `day_figure()` put the code of the day into `customdata` when the name of the day is already on the axis?

??? success "Answer"

    The name is for people, it can be translated or shortened. The code is for the program, which uses it to search the data. A click returns both, and it is better to rely on the one that will not change.

**2.** How does `State` differ from `Input`, and what happens if you replace one with the other in the report?

??? success "Answer"

    Both pass a value to the function, but only `Input` calls it. With `Input` everywhere the report would download after every change of the days.

**3.** Why can't two functions write to one `Output`, and how do you get around it?

??? success "Answer"

    It is not clear whose value is right. Write one function with several `Input`s and ask `ctx.triggered_id` who called it.

**4.** The global variable `rich` did no harm in step 3. Why did it become a problem in step 7?

??? success "Answer"

    In step 3 it was only read, and the data was the same for everyone. In step 7 it would have to change, and everyone has their own data.

## What's next: do it yourself

1. **One more click.** Let a click on a bar in `bills` show a table of the bills of that size.
2. **Lunch or dinner.** Add a `dcc.Checklist` with the shifts. Which of the six functions must listen to it? Extend the table from step 8 first.
3. **Drop the file.** A “Back to demo data” button. Who already writes to `orders`, and what follows from that?
4. **A test.** Check that a new file resets the chosen day.

A bigger Dash dashboard, with two pages, tabs and a chain of filters, is [Dash and Plotly for Marta Petrivna](../dashboards/dash.md). How Dash works inside is in [Dash architecture](dash_architecture.md).

## Documentation { #docs }

- [Dash: Basic callbacks](https://dash.plotly.com/basic-callbacks): `Input`, `Output`, `State`.
- [Dash: Interactive graphing](https://dash.plotly.com/interactive-graphing): `clickData`, `hoverData`, `selectedData`.
- [Dash: Determining which callback input changed](https://dash.plotly.com/determining-which-callback-input-changed): `ctx.triggered_id`.
- [Dash: Sharing data between callbacks](https://dash.plotly.com/sharing-data-between-callbacks): `dcc.Store` and why not global variables.
- [Dash: Upload](https://dash.plotly.com/dash-core-components/upload) and [Download](https://dash.plotly.com/dash-core-components/download).
- [Dash: Testing](https://dash.plotly.com/testing): tests of functions and `dash_duo`.
