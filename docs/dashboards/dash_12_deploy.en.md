# Deploy Dash on Render and run it in Docker

Lesson 12/12 · [Setup](dash.md#setup) · [Project files](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

From the project directory run `python app.py`.

## Step 12. Deployment { #step-12 }

Marta Petrivna asks: "Can I have a link, so that I open this on my phone before a trip?" Anna asks herself: "What makes a server that runs in my terminal different from a server that you can trust the internet with?"

`python app.py` is a development server: one process, `debug=True`, not for the internet. On a server Dash is run with **gunicorn**, a WSGI server with several worker processes. It needs a Flask object, which is why `app.py` has the line `server = app.server`:

```bash
gunicorn app:server --bind 0.0.0.0:8050 --workers 2
```

`app:server` means "module `app.py`, variable `server`". Each worker is a separate process with its own copy of the data: two workers, two DataFrames in memory (the price table takes about 9 MB, so this is no problem; with gigabytes of data it would be). gunicorn works on Linux and macOS; on Windows check with `python app.py` or in WSL.

### Free hosting on Render { #render-free }

“If I close my laptop, will you still have the map?”

“Send me the link. Let’s try it on my phone.”

One `Free` web service is enough for a classroom demo. The repository includes a [Blueprint](https://github.com/NikoriakViktor/data-science-visualization/blob/main/projects/dash_bread/render.yaml) describing the environment and commands for Render. Choose **one** deployment method to avoid creating two services.

1. Fork the book repository on GitHub. Make sure your branch includes `projects/dash_bread/render.yaml` and both CSV files under `data/`.
2. In the [Render Dashboard](https://dashboard.render.com/) choose **New → Blueprint**, connect the fork and select the branch. Set **Blueprint Path** to `projects/dash_bread/render.yaml` relative to the repository root.
3. Check that the preview creates one Web Service on **Free**. Adjust the service name in YAML if needed. Apply the configuration, wait for Live and copy the assigned `onrender.com` URL.
4. Open the address with `/map` appended in a private tab on a phone. Change month, tap Kyiv and check both prices. If only the heading appears, inspect the service logs and `/_dash-update-component` responses.

Under the [Free plan](https://render.com/docs/free) the web service sleeps after 15 minutes without inbound traffic. The first visit may take about a minute. The workspace shares 750 free hours per calendar month. Separate build and bandwidth limits apply. Open the page before class. Local file changes are ephemeral, so update CSVs through the repository. See [Blueprints](https://render.com/docs/infrastructure-as-code) and the [YAML specification](https://render.com/docs/blueprint-spec).

#### Alternative. Configure a Web Service manually

The app reads `data/` from the repository root, so the hosting must see the whole repository, not only the `projects/dash_bread` folder. What the repository must have: `projects/dash_bread/` (code, `requirements.txt`), `data/wfp_food_prices_ukr.csv` and `data/exchange-rates_ukr.csv`.

1. Push the repository (your fork of the book) to GitHub.
2. On [render.com](https://render.com) → **New → Web Service** → choose the repository.
3. Fill in the fields (the field names in the Render interface may differ slightly):

    | Field | Value |
    |---|---|
    | Language | `Python 3` |
    | Root Directory | empty (the repository root, so that `data/` is visible) |
    | Build Command | `pip install -r projects/dash_bread/requirements.txt` |
    | Start Command | `gunicorn --chdir projects/dash_bread app:server --bind 0.0.0.0:$PORT --workers 1 --threads 2 --timeout 90 --no-control-socket` |
    | Instance Type | `Free` |

4. **Create Web Service**. Render builds the app and gives an address like `https://<name>.onrender.com`.

`--chdir projects/dash_bread` makes gunicorn go into the app folder, so that `import app`, `pages/` and `assets/` are found; Render fills in the value of the `PORT` environment variable itself. A free service goes to sleep when there are no requests for a long time, and the first request after a pause answers slowly; for a demo to Marta Petrivna this is fine, for daily work it is not.

Check the start command locally from the repository **root**, the same way Render runs it:

```bash
gunicorn --chdir projects/dash_bread app:server --bind 127.0.0.1:8050
```

### Docker

The same app in a container, for any hosting that accepts Docker images. The image is built from the repository **root**, because `data/` lies above `projects/dash_bread`:

```dockerfile title="projects/dash_bread/Dockerfile"
# Build from the repository ROOT, so that the data/ folder is in the context:
#   docker build -f projects/dash_bread/Dockerfile -t dash-bread .
#   docker run --rm -p 8050:8050 dash-bread
FROM python:3.12-slim

WORKDIR /app
COPY projects/dash_bread/requirements.txt projects/dash_bread/requirements.txt
RUN pip install --no-cache-dir -r projects/dash_bread/requirements.txt

# only the two CSV files the app reads, not the whole data/ folder (it has a 32 MB file)
COPY data/wfp_food_prices_ukr.csv data/exchange-rates_ukr.csv data/
COPY projects/dash_bread projects/dash_bread

WORKDIR /app/projects/dash_bread
ENV PORT=8050
EXPOSE 8050
CMD ["sh", "-c", "gunicorn app:server --bind 0.0.0.0:${PORT} --workers 2"]
```

```bash
docker build -f projects/dash_bread/Dockerfile -t dash-bread .
docker run --rm -p 8050:8050 dash-bread       # → http://127.0.0.1:8050
```

Inside the container `find_data_dir()` walks up from `/app/projects/dash_bread/data.py` and finds `/app/data`: the same logic as on your computer.

### What to check before showing it

- [ ] `pytest tests -q` is green;
- [ ] `gunicorn app:server` starts, and `GET /` and `GET /_dash-layout` return 200;
- [ ] there are no red errors in the browser console (F12 → Console);
- [ ] `app.run(...)` has no `debug=True` for production; gunicorn does not call it anyway, because `app.run` is under `if __name__ == "__main__"`.

## Errors and problems { #problems }

| Problem | Cause | Fix |
|---|---|---|
| `ObsoleteAttributeException: app.run_server has been replaced by app.run` | code from an old tutorial, Dash 4 | `app.run(debug=True)` |
| `FileNotFoundError` on `read_csv("data/...")` | a path relative to the current terminal folder | look for `data/` from `__file__`, like `find_data_dir()` |
| the chart does not update, the browser shows "ID not found in layout" | a typo in an `id`, or the component is created later by another callback | fix the `id`; for dynamic components use `suppress_callback_exceptions=True` |
| "Duplicate callback outputs" | two callbacks write to one property | one callback with several `Input`s and `ctx.triggered_id`; or `allow_duplicate=True` |
| the arguments got "mixed up" | the order of function parameters does not match the order of `Input`/`State` in the decorator | all `Input`s first, then `State`, in the same order |
| every click means seconds of waiting | the CSV is read inside a callback | read once: `lru_cache` or at module level; in the callback only filter |
| the data changed "by itself" after a few clicks | a callback changed the cached DataFrame in place | in callbacks only `df[mask]`, `assign`, `groupby`: new objects |
| the chart is empty right after startup | `prevent_initial_call=True` and no initial `figure` | put a figure into the layout or remove `prevent_initial_call` |
| the accent line is under the grey ones | `px.line` on more than 1,000 rows draws WebGL over SVG | `render_mode="svg"` |
| `add_vline` / `add_hline` is invisible with `template="simple_white"` | in the template `shapedefaults` has `line.width = 0`, lines without an explicit width become invisible | set `line_width=` explicitly (in `figures.py` it is `line_width=1.5`) |
| "saw tooth" in January on the rate chart | yearly `Annual value` rows and a second FAO series in `exchange-rates_ukr.csv` | filter by `Element` and `Months != "Annual value"` |
| `PageError: dash.register_page() must be called after app instantiation` | a page module was imported before `Dash(use_pages=True)` | first `import app`, then the pages |
| the styles did not apply | `assets/` is not next to the file that creates `Dash` | move `assets/` or set `assets_folder=` |
| `ElementClickInterceptedException` in `dash_duo` | the menu option is outside the visible part of the list | type text into `.dash-dropdown-search`, then click the option |
| "ModuleNotFoundError: No module named 'app'" on Render | gunicorn starts from the repository root | `gunicorn --chdir projects/dash_bread app:server ...` |

## Summary

| Concept | What to remember |
|---|---|
| `Dash(__name__)`, `app.run(debug=True)` | a Flask server + a React page; `debug` is hot reload and the error panel |
| layout | a tree of `html.*` and `dcc.*`; `id` is the address for callbacks |
| data | a path from `__file__`, read once (`lru_cache`), in callbacks only filter |
| figure | Plotly Express + `update_traces`/`update_layout`/`add_annotation`; a conclusion title from the data |
| callback | `Output` ← function ← `Input`; `State` is read but does not trigger |
| `prevent_initial_call`, `PreventUpdate` | do not compute at startup; "change nothing" |
| chain | the output of one callback is the input of another; Dash handles the order itself |
| `dcc.Tabs`, `dcc.Store` | a tab is one more `Input`; `Store` is the user's state in the browser |
| pages | `use_pages=True`, `register_page`, `page_container`, `@callback` in modules |
| tests | callbacks are ordinary functions; `dash_duo` for one browser test |
| deployment | `server = app.server`, `gunicorn app:server`, Render or Docker |

**What's next:** Streamlit is a different approach to the same dashboard (the script reruns from top to bottom instead of callbacks), see the reference page ["Streamlit"](../reference/streamlit.md); and so that the data does not live in CSV files, [DuckDB and a data lake](../intro_duckdb.md). The next page in the menu is [Practice](../practice/index.md): short notebooks with tasks for chapters 1–5, if you want to strengthen pandas, charts and SQL on the same data.

## 🧭 Check your understanding { #check }

The dashboard works, and now the questions come from those it was built for. Try to answer yourself before you open the answer.

**1. Taras:** "Why `State`? Why not make everything an `Input`, and let the chart update by itself?"

??? success "Answer"

    `Input` starts the callback on every change, `State` is only read at the moment of the call. With the slider as an `Input` the chart would be recalculated for every intermediate year, and Marta Petrivna would see flickering. In step 6 changes of the menu and the slider without a click gave no requests to the server at all: computing happens only when the user said `Показати`.

**2. Marta Petrivna:** "Why do you have the median and not the average price? At least I understand the average."

??? success "Answer"

    Because one market with a strange price drags the average after it. For sugar in April 2022, Kherson with 64.69 UAH/kg raised the mean to 29.50, while the median stayed at 27.74, the price of the other 20 markets. The mean would show a rise across the whole country that never happened.

**3. Taras:** "Why is the product choice kept in `dcc.Store` and not in a global variable? A variable is simpler."

??? success "Answer"

    Users served by the same process share its global variable. Taras could select oil and change Marta Petrivna’s selection too. Each gunicorn worker has its own copy, so the next request could reach a different value. `dcc.Store` keeps the selection in the browser and sends it to a callback that reads `data` as an `Input` or `State`.

**4. Anna asks herself:** "Why did `update_trend` fire although the unit stayed `KG`?"

??? success "Answer"

    Dash does not compare the old and new values: if a callback **wrote** `unit.value`, everyone depending on it starts. In the browser, changing sugar to rice gives two requests, and the title changed to rice. That is why the chain works: the chart always gets the fresh product, even when the unit is the same.

**5. Marta Petrivna:** "You showed that bread gets more expensive faster than the dollar. Why should I believe this is not a 'tuned' chart?"

??? success "Answer"

    Price and rate are turned into an index (the first common month = 100) on one axis, without a second axis whose scale could be chosen so that the lines meet or part. The numbers on the page are computed from the data (`price_vs_rate`), and the test `test_rate_page` watches that the number of common months stays 86: doubled rate months (100 rows instead of 86) would break both the chart and the test.

## Practice { #practice }

There is no separate practice notebook for this chapter: practice here means changing the dashboard itself in `projects/dash_bread/`.

**Task.** Taras suggests: "Also show where bread is **the cheapest**: I will buy there with all the fund's money and deliver to where it is the most expensive." Add a fifth KPI card `Найдешевше` ("The cheapest") to the `Огляд` page. For first grade bread in kilograms, all years, it must show **Dnipropetrovsk, 40.81 UAH/kg** (August 2026).

??? tip "Hint"

    `data.latest_by_market()` already sorts the markets from the cheapest to the most expensive: the most expensive is `latest.iloc[-1]`, so the cheapest is `latest.iloc[0]`. Add two keys to the `data.kpis()` dictionary and one more `kpi_card(...)` in `components.kpi_cards()`; you do not need to change the callbacks, they already return the whole list of cards.

    After the change `pytest tests -q` shows two red tests: `test_kpi_cards_values` and `test_step_08_one_callback_two_outputs` check that there are exactly four cards. These tests are doing their job: update the expectations in them. We checked this path: `home.update_kpis(...)` returns the fifth card `['Найдешевше', 'Dnipropetrovsk', '40.81 грн/кг']`.

## Socratic dialogue. What changed at the market? { #socratic-map }

“Yesterday that dot was green. Today it’s orange. The price went up,” Taras said.

“You switched months,” Solomiia reminded him. “How much was it?”

“Let’s say fifty.”

“And the median?”

“Fifty-five.”

“Keep the price at fifty. What median would change its colour?”

**Pause and pick a number before reading on.**

“Forty-five. Wait. I haven’t even looked at the second price.”

“What will you check now?”

Taras opened both months and wrote down the market name, the unit and the two prices. Then he went back to the list of markets.

“What if a different set of cities reported prices this time?”

Marta Petrivna paused by the board.

“I sign off on the purchase at nine. If you haven’t matched the markets yet, what will I see on screen?”

“I could take the colour off,” Taras offered.

“How will I tell a market where the price stayed the same from one where you’re waiting for a reply?”

**Try writing both labels.** In the first case we have two prices of 50 hryvnias per kilo. In the second we have only the first price.

“‘Was 50, now 50 UAH/kg’ and ‘Waiting for second price’,” Taras read out. “I’ll add the time of the last call to the second one.”

“Good. In the morning I’ll start with the people we need to call back.”

Solomiia went back to Taras’s question about the cities.

“Remember [Mykolaiv and the median](../01a_statistics.ipynb)? What would you do if July and August each had twenty-two markets?”

“Twenty-two and twenty-two… I was going to say everyone’s there. What if one dropped out and another joined?”

He wrote the names in two columns and drew lines between matches.

“For first-grade bread in August 2026 I have all 22 pairs. If there were no lines at all, I could still compare two medians. I couldn’t tell you how the price changed at any particular market.”

**Try this in `projects/dash_bread`.** Compare the sets of market names for one product and unit. Then replace one name in one set with a made-up name. Which check detects the change?

```python
import data

quotes = data.select_prices(data.DEFAULT_COMMODITY, "KG", [2026, 2026])
july = set(quotes.loc[quotes.date.dt.month == 7, "market"])
august = set(quotes.loc[quotes.date.dt.month == 8, "market"])
print(len(july), len(august), len(july & august))
print(july - august, august - july)
```

“Remember our eleven o’clock coffee?” Taras asked. “How about another one on Saturday? No laptop this time.”

“How will you know when I’m there?”

“I’ll be there at half past ten.”

Solomiia hid a smile behind her cup.

That evening a voice message came from the front. Four seconds. A spoon clinked against a metal mug.

> **Maksym**<br>
> My turn. Can you hear it?

Anna held the phone closer to the kettle and pressed record.

## Documentation { #docs }

- [Basic Callbacks](https://dash.plotly.com/basic-callbacks): `Input`, `Output`, `State`, several outputs and the initial callback call.
- [Advanced Callbacks](https://dash.plotly.com/advanced-callbacks): `PreventUpdate`, `no_update`, `prevent_initial_call`, `ctx.triggered_id` and how Dash orders chains.
- [Sharing Data Between Callbacks](https://dash.plotly.com/sharing-data-between-callbacks): why not global variables and how `dcc.Store` works.
- [Multi-Page Apps](https://dash.plotly.com/urls): `use_pages=True`, `register_page`, `page_container`.
- [Dash Testing](https://dash.plotly.com/testing): the `dash_duo` fixture and browser tests.
- [WebGL vs SVG](https://plotly.com/python/webgl-vs-svg/): when Plotly draws `scattergl` and what it means for the trace order.

### Other sources

- Dash: [documentation](https://dash.plotly.com/), [dcc.Store](https://dash.plotly.com/dash-core-components/store), [External Resources (`assets/`)](https://dash.plotly.com/external-resources), [Deployment](https://dash.plotly.com/deployment)
- Plotly: [Plotly Express](https://plotly.com/python/plotly-express/), [Styling Plotly Express](https://plotly.com/python/styling-plotly-express/), [Hover text and formatting](https://plotly.com/python/hover-text-and-formatting/)
- Deployment: [gunicorn](https://gunicorn.org/), [Render: Deploy a Python web app](https://render.com/docs/deploy-flask)
- Storytelling: Cole Nussbaumer Knaflic, *Storytelling with Data: Let's Practice!* (Wiley, 2019)
- Data: [HDX: Ukraine Food Prices (WFP)](https://data.humdata.org/dataset/wfp-food-prices-for-ukraine), [HDX: Ukraine](https://data.humdata.org/group/ukr); a description of the files is in [`data/README.md`](https://github.com/NikoriakViktor/data-science-visualization/blob/main/data/README.md)

## Next

[Data ethics. But I removed the names](../06_ethics.ipynb). Anna prepares a slide for the board. Taras recognises a household without seeing a single name.

---

**Try it yourself.** Prepare Dash for Gunicorn. Check that the map and charts load from a direct link after a fresh start.

← [11. Testing Dash data, callbacks and the interface](dash_11_tests.md) · [Data ethics](../06_ethics.ipynb) →
