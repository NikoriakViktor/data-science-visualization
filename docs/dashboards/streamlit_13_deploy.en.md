# Deploy Streamlit with Community Cloud and Docker

Lesson 13/13 · [Setup](streamlit.md#setup) · [Project files](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

From the project directory run `streamlit run streamlit_app.py`.

## Step 13. Deployment { #step-13 }

“I sent Marta Petrivna the link, but she can’t open it.”

“Read me the address.”

“`localhost`… Oh.”

On Marta’s phone, `localhost` means the phone itself. So far the app has been running on Solomiia’s laptop. To let Marta open it on the road, we’ll run the app on a server and give her its web address.

### Streamlit Community Cloud

A free hosting service from the Streamlit developers. It takes the code straight from a GitHub repository, so Marta Petrivna gets a link, and Anna updates the dashboard with an ordinary `git push`.

1. Make a **fork** of the [`streamlit-bread-dashboard`](https://github.com/NikoriakViktor/streamlit-bread-dashboard) repository into your GitHub account. The data is already inside.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. **Create app** → deploy an app from a GitHub repository (step by step with pictures in the [Community Cloud documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)).
4. Fill in the form:
    - **Repository**: `<your-account>/streamlit-bread-dashboard`;
    - **Branch**: `main`;
    - **Entrypoint file path** (the path to the main file): `streamlit_app.py`;
    - **App URL**: a short address, for example `bread-by-oblast`.
5. **Advanced settings** → **Python version**: `3.12`, as in the book. The app needs no secrets.
6. **Deploy**. The first run installs the dependencies from `requirements.txt`, so for the first minutes you will see a build screen with a log instead of the dashboard.

What the hosting takes from the repository:

| File | Why |
|---|---|
| `streamlit_app.py`, `app_pages/`, `app_data.py`, `bread_data.py`, `charts.py` | the app itself |
| `requirements.txt` | dependencies: Community Cloud looks for the dependency file in the folder of the main file, then in the root of the repository ([documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)) |
| `.streamlit/config.toml` | the theme; the hosting reads it only from the root of the repository ([documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization)) |
| `data/wfp_food_prices_ukr.csv` | the data |

The `step_*.py` files, `tests/` and `Dockerfile` are not used by the hosting; they do no harm.

Marta Petrivna opens the link on Monday morning, and instead of the dashboard there is a page with a button. Nothing is broken: after 12 hours without visitors the app **goes to sleep**, and anyone with the link can wake it up ([documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app)). For a learning project this is fine. If the screen must open instantly every time, you need your own server and Docker.

!!! warning "What to check before deployment"
    - Paths to data are built from `__file__`, not from the current folder ([step 3](streamlit_03_cache.md#step-3)): on the server the working folder is different from yours.
    - `requirements.txt` has everything the app imports. What is not in the file is not on the server, even if it is installed locally.
    - Secrets (passwords, API keys) go only into **Advanced settings → Secrets**, never into the repository.

### Docker

If the dashboard must live on your own server, we build an image. The data lies next to the code, so the build context is the project folder itself:

```dockerfile
# docker build -t bread-dashboard .
# docker run --rm -p 8501:8501 bread-dashboard      → http://localhost:8501
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"
CMD ["streamlit", "run", "streamlit_app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
```

Next to it is `.dockerignore`: whatever is named there does not get into the image.

```text
.git
.venv
__pycache__
.pytest_cache
tests
docs
```

```bash
cd streamlit-bread-dashboard
docker build -t bread-dashboard .
docker run --rm -p 8501:8501 bread-dashboard
```

We built the image and started the container: `/_stcore/health` answered `ok`, and the "Where to deliver" page opened with the same numbers. `--server.address=0.0.0.0` is required: without it the server listens only inside the container.

More about deployment is in the reference page, section ["Deployment"](../reference/streamlit.md#deploy).

---

## Speed { #performance }

A dashboard on 16,671 rows works instantly, but it is worth forming good habits at once:

- **Cache the source, filter outside the cache.** `load_prices()` has one entry in the cache; `filter_prices` and `change_by_oblast` work with the DataFrame in memory on every click.
- **Read only what you need.** `usecols` in `read_csv` takes 6 columns out of 16, and the filter immediately drops extra products and years: of the 112,259 rows of the file, 16,671 stay in memory. By our measurement (`memory_usage(deep=True)`) this is 1.5 MB instead of 22.7 MB if we read the whole file.
- **A cached function returns a copy.** `st.cache_data` gives every call a copy of the DataFrame, so changes in one rerun do not spoil the cache for other users.
- **If the data is updated** (Taras adds a new CSV every week), add `ttl`: `@st.cache_data(ttl="1d")`, and the cache expires after a day.
- **When it becomes slow:** an `st.form` collects several filters into one submit, and `@st.fragment` reruns only a part of the page. Both are in the reference page, sections ["Forms: one submit instead of many reruns"](../reference/streamlit.md#forms) and ["Fragments: rerunning only a part of the page"](../reference/streamlit.md#fragment).

## Errors and problems { #troubleshooting }

| Problem | Cause | What to do |
|---|---|---|
| `python app.py` prints `Warning: to view this Streamlit app on a browser, run it with...` | the file was run without the Streamlit server | `streamlit run app.py` |
| `streamlit: command not found` / command not recognised | the virtual environment is not activated | activate `.venv` or run `python -m streamlit run ...` |
| `FileNotFoundError: ... 'data/wfp_food_prices_ukr.csv'` | a relative path is counted from the current terminal folder | a path from `__file__`, like `find_data_dir()` |
| every click is slow, the terminal shows a CSV read every time | the data is read without a cache | `@st.cache_data` on the reading function |
| `StreamlitWidgetAlreadyInstantiatedError` after the "Reset" button | `st.session_state[key]` was changed after the widget was created | an `on_click` or `on_change` callback |
| `The widget with key "years" was created with a default value but also had its value set via the Session State API.` | the default value is both in the widget argument and in `session_state` | keep the value in one place (`DEFAULTS`) |
| the KPI "jumps" although prices did not change | the mean is computed over different sets of regions in different years | compare only regions with both years (`dropna()` in `change_by_oblast`) |
| the page shows `Нема з чим порівняти` ("Nothing to compare") instead of the KPIs | a period of one year, or regions without prices for both years | widen the `Період` (Period) slider or change the regions |
| the filters reset when you go to another page | the widgets are created on the page, not in the entry point | widgets with `key` in `streamlit_app.py` before `page.run()` |
| the theme from `config.toml` did not apply | the file is not in `.streamlit/` next to the script or in the current folder, or the page was not reloaded | check the path `.streamlit/config.toml`, reload the page (`F5`) |
| the page does not open in the container | the server listens only on the container's `localhost` | `--server.address=0.0.0.0` and `-p 8501:8501` |
| `ModuleNotFoundError` on Community Cloud | the library is not in `requirements.txt` | add it to the file and `git push` |

## What's next { #next }

The same screen in Dash, with a layout and callbacks instead of rerunning the script, is built by Anna on the next page, ["Plotly Dash Tutorial: a Python Dashboard in 12 Steps"](dash.md). The theory of Dash is covered in the reference page ["Dash architecture"](../reference/dash_architecture.md) and in the section ["The Dash app"](../intro_pandas.md#architecture). If Anna wants to share the filters as a link, the next step is `bind="query-params"` in the widgets; if Taras starts adding data every week, `ttl` in the cache and DuckDB from [chapter 5](../05_duckdb_data_lake.ipynb) instead of the CSV.

## 🧭 Check your understanding { #check }

A week later Marta Petrivna uses the dashboard every day, and Taras, who also wants to learn, asks Anna questions. Try to answer yourself before you open the answer.

**1. Taras:** "Why don't you just read the CSV at the top of the file, like in a notebook? It worked there."

??? success "Answer"

    In a notebook a cell runs once. In Streamlit the file runs from the first line on **every** user action (step 2), so reading at the top of the file would repeat on every click. `st.cache_data` keeps the code top-down, but the function body runs only once for the same arguments.

**2. Marta Petrivna:** "Why does the card show 21 regions and not 24? Did you lose three regions?"

??? success "Answer"

    No: WFP has no 2025 prices for Donetsk, Luhansk and Odesa oblasts. If the 2021 mean were computed over 24 regions and the 2025 mean over 21, the change would depend on the set of regions, not on prices (the naive attempt in step 5: 141.4% against 137.7% for 2019 → 2025). So we compare only regions with both years and honestly write under the chart which ones dropped out.

**3. Taras:** "Why does the Reset button work through `on_click` and not through `if st.button(...)`? The second way is shorter."

??? success "Answer"

    Because `if st.button(...)` runs in the middle of the script, when the widgets with these `key`s have already been created in this run, and Streamlit forbids changing their state (`StreamlitWidgetAlreadyInstantiatedError`). The callback runs **before** the rerun, so the widgets are then created with the new values.

**4. Anna asks herself:** "Why don't `bread_data.py` and `charts.py` import `streamlit`?"

??? success "Answer"

    So that the logic can be checked with ordinary `pytest`, called from a notebook and moved to another framework (for example, Dash) without changes. The Streamlit files only read widgets and show the result; a fast test without a browser catches a calculation error.

**5. Taras:** "Why don't tabs make the dashboard faster, but separate pages do?"

??? success "Answer"

    The code of all tabs runs on every rerun (in step 8 `AppTest` sees two charts although one tab is open): a tab only hides the result. Of the `st.navigation` pages only the chosen one runs (`page.run()`), so heavy code on another page does not run until you go there.

## Practice { #practice }

There is no separate practice notebook for this chapter: practice here means changing the dashboard itself in your fork of the `streamlit-bread-dashboard` repository.

**Task.** Marta Petrivna asks for a fourth card on the "Where to deliver" page: **where the product became expensive the least**. Add it next to the three existing cards, and a test in `tests/test_bread_data.py` checking that for first grade bread 2021 → 2025 the smallest growth is in Sumy oblast, +55.2%.

??? tip "Hint"

    The `change_by_oblast` table is already sorted from the largest growth to the smallest, so the row you need is the last one: `table.iloc[-1]`. Add two keys to the `kpis()` dictionary (for example, `"slowest"` and `"slowest_pct"`), also in the `if table.empty` branch, with the value `None`. In `app_pages/regions.py` use `st.columns(4)` and a fourth `metric` with `delta_color="inverse"`.

    After the change `pytest` shows one red test, `test_first_page_answers_where_to_go`: it checks that there are exactly three cards. That is the test doing its job; add `"Найменше зростання"` ("Smallest growth") to its list. We checked this path: with the fourth card `AppTest` shows `Найменше зростання · Сумська · +55,2%`.

## What would you ask next? { #socratic-dialogue }

Taras turned the laptop towards Solomiia.

“Bread prices rose least in Sumy oblast. I’d send the truck there last.”

Solomiia glanced at Anna. Anna waited.

**Pause for a moment.** You’re in Solomiia’s place. What one question could help Taras test his decision? Put it into words before you read on.

“Taras, how many days will their bread last?”

“How would I know? All I’ve got here is prices.”

“How little would they have to have left for you to send the truck there first?”

“If they only had enough for today… I’d send it right now.”

“What would change on your chart?”

Taras ran his finger along the shortest bar.

“Nothing. Hang on. I’d be looking at the same 55.2% both times.”

Solomiia waited.

“Let me work this out,” Taras said. “The page says ‘Where to deliver’. What did I actually calculate? Where bread prices rose and by how much between 2021 and 2025. That’s my title. And I’ll ask Marta Petrivna who collected today’s requests and stock figures.”

Taras turned in the doorway.

“Half past six tomorrow?”

“It’s my day off.”

“Oh. Well, then …”

“Taras, just once, let’s have coffee when it’s light out.”

He smiled.

“Eleven?”

Solomiia nodded.

“Here in the kitchen?” she asked.

Taras glanced at Anna, who had suddenly taken a great interest in the water level in the kettle.

“Here,” he said. At the door he added, a little more quietly, “For now.”

When Taras left, Anna asked a question.

“You knew what to tell him straight away. What were you waiting for?”

“I wanted to hear what he’d ask himself.”

You’ve just seen **Socratic maieutics** in practice. Solomiia invited Taras to imagine a different situation and test whether his conclusion still held. Keep the question he came up with for your own work. “What did I actually calculate?”

**Your turn.** Taras says that with prices for 21 of 24 regions, the conclusion is almost certainly right for the whole country. What two questions would you ask him? Which part of your own answer would you reconsider depending on what you hear?

---

On Monday Marta Petrivna found the cooking oil herself. She didn’t even call. She just sent a screenshot and a thumbs-up.

“Anna,” Solomiia called from the kitchen. “I’ve put the kettle on.”

“Coming.”

“Bring your phone.”

## Documentation { #docs }

- [Streamlit: Main concepts](https://docs.streamlit.io/get-started/fundamentals/main-concepts): the "Data flow" section, why the file runs from top to bottom on every action.
- [Caching overview](https://docs.streamlit.io/develop/concepts/architecture/caching): the difference between `st.cache_data` and `st.cache_resource`, `ttl`, copies of the result.
- [Session State](https://docs.streamlit.io/develop/concepts/architecture/session-state): `key`, the `on_click`/`on_change` callbacks and the order in which they run.
- [`st.metric`](https://docs.streamlit.io/develop/api-reference/data/st.metric): `delta`, `delta_color="inverse"`, `border`.
- [Pages and navigation](https://docs.streamlit.io/develop/concepts/multipage-apps/page-and-navigation): `st.Page`, `st.navigation`, page addresses.
- [App testing](https://docs.streamlit.io/develop/api-reference/app-testing): `AppTest`, how to "press" a widget in a test and check the result.

---

**Try it yourself.** Prepare the app for deployment. Check the CSV path and explain why your localhost address does not open your dashboard on Marta’s phone.

← [12. Test Streamlit with pytest and AppTest](streamlit_12_tests.md) · [1. Dash and Plotly in 12 lessons. Your first app](dash.md) →
