# Data Science with Python: a Free Book on pandas and Charts

**In short.** This is a free book on data analysis in Python: pandas, charts in Matplotlib, Seaborn and Plotly, SQL in DuckDB, dashboards in Streamlit and Dash. The book combines open data about Ukraine with fictional datasets for practice. If you already know the basics of Python, start with chapter 1.

![Data analysis with Dash and pandas: charts, a table and a dashboard](assets/img/data-analysis-dash-pandas.webp){ width="1536" height="840" style="height:auto;border-radius:12px" }

**Author:** Viktor Nikoriak · **Edition:** 1.0 · **Python:** 3.12 · **Updated:** 30 December 2026

An open book about data analysis and visualization in Python: the way from a table in pandas, through charts in Matplotlib, Seaborn and Plotly and SQL in DuckDB, to your own interactive dashboards in Streamlit and Dash.
Examples draw on open Ukrainian data about food prices, salaries, exchange rates, ports and climate, alongside fictional scenarios.

Read the book online. To run code, use **Open in Colab** at the top of each notebook. Some data is embedded in the notebooks and the code downloads the rest.

**What you need to know first:** Python at the level of the book [Python Fundamentals](https://nikoriak.dev/python-fundamentals/en/): lists and dictionaries, functions and `lambda`, files and CSV, modules and `pip`. The book explains pandas, charts and SQL from zero.

[**Practice**](practice/index.md) includes 31 short notebooks and 173 tasks with automatic checks and solutions, one notebook per topic.

## The story that runs through the book

In [Python Fundamentals](https://nikoriak.dev/python-fundamentals/en/), Maksym taught Anna to program at the Smachno café. **Anna** now works as a data analyst at the Bread Basket charity. **Maksym** is serving on the front line. They used to spend an entire evening arguing over one line of code. Some days all they have together is a handful of words on a screen.

[At the end of Python Fundamentals](https://nikoriak.dev/python-fundamentals/en/07_concurrency/06_asyncio/#two-seats), Maksym asks Anna to tell him about her day. She takes off her coat and sits back down. [Chapter 1](01_pandas_foundation.ipynb) opens with the very same words. Listen for the last minute of her message. Maksym listens to it twice.

**Solomiia**, a young volunteer who takes calls from local communities, wants to understand how those conversations turn into delivery decisions. Anna helps her work out what one row represents, which prices they can compare and what a chart leaves out.

**Marta Petrivna** runs the charity and decides where to send food parcels. **Taras** drives the charity’s van and collects market prices. Sometimes the only way to answer Marta Petrivna’s question is to call the people who collected the figures.

Later two more people join the story: **Uliana**, the coordinator of the donor organization that pays for the fund's purchases
(chapters 2–4), and **Ihor**, the technical director of the delivery service "Smachno", the same one that Anna started to write; now it is a partner of the fund (chapter 5).

When you reach [the checks before dispatch](05a_quality.ipynb), notice who’s asking the questions now. In [the dashboard conversation](dashboards/streamlit_13_deploy.md#socratic-dialogue), Solomiia waits for Taras to spot his own mistake. At [the defence](08a_defence.ipynb) · [Defending a budget. One kopeck](08b_budget.ipynb), Anna must decide whether to step in when the room goes quiet.

## What is inside

The order is the same as in the menu: every page builds on the previous ones, so the first time it is better to read them in a row.

| Technology | Theory and learning path | Practice and reference |
|---|---|---|
| **Pandas** | [Series, DataFrame, CSV, filters, groupby](01_pandas_foundation.ipynb) | [7 practice notebooks](practice/01_pandas/index.md) |
| **[Analysis patterns](patterns/index.md)** | [The same month last year](patterns/01_same_month.ipynb) | A price rise or just the season? Market prices and port cargo |
| | [A common start](patterns/02_common_start.ipynb) | What is growing faster when the numbers differ in size? Campaigns, prices and the harvest |
| | [Share of the whole](patterns/03_share.ipynb) | Did it grow by itself or with everything else? Donations, ports and foods that went up |
| | [The top in each group](patterns/04_top_in_group.ipynb) | Who comes first in each campaign, region and year, not in the whole table |
| | [The moving average](patterns/05_moving_average.ipynb) | What is really going on when the numbers jump every day. Donations, carrots, the port |
| | [The running total](patterns/06_running_total.ipynb) | How many donors give half of the money, and are we collecting more than last year |
| | [Levels](patterns/07_levels.ipynb) | Whom to call and whom to write to: where to draw the line. Donors, bread, the port |
| [**Statistics · 15 lessons**](statistics_guide.md) | [Who does the average describe?](01a_statistics.ipynb) · [2. Prices at the same markets](01a_markets.ipynb) · [Sampling and uncertainty](01b_sampling.ipynb) | Compare 21 markets and draw samples from 12 households |
| **Probability** | [Probability and distributions](01c_probability.ipynb) · [Confidence intervals](01d_confidence.ipynb) | All 220 possible samples of three households · Exact coverage |
| **At the bakery** | [Central limit theorem](01e_clt.ipynb) · [p-value](01f_p_value.ipynb) | Who waited four minutes? · Four long waits in ten visits |
| **Two envelopes** | [Type I and Type II errors](01g_errors.ipynb) | False alarms · Missed changes · Statistical power |
| **Twelve kopiykas** | [Statistical and practical significance](01h_significance.ipynb) | Sign test · Effect size · Delivery costs |
| **The board report** | [Correlation and causation](01i_causality.ipynb) · [Simpson’s paradox](01j_simpson.ipynb) | Did the parcels help? · Why are both dispatchers right? |
| **Two messages** | [A/B testing](01k_ab_test.ipynb) · [Sample size and power](01l_power.ipynb) | Five calls · How many households should we invite? |
| **Drivers’ lunches** | [Bootstrap](01m_bootstrap.ipynb) · [Choosing a statistical test](01n_tests.ipynb) | Twelve receipts · [Quick guide](reference/statistical_tests.md) |
| **Matplotlib** | [10 lessons from WFP prices to an annotated report](02_matplotlib.ipynb) | [5 notebooks on visualization](practice/02_matplotlib/index.md) |
| **Checking a chart** | [Scale, uncertainty and colour](02a_visual_checks.ipynb) | Cropped bars · Confidence interval · Monochrome print |
| **Seaborn and Plotly** | [7 lessons on distributions, correlations and interactive charts](03_seaborn_plotly.ipynb) | [5 practice notebooks](practice/03_seaborn_plotly/index.md) |
| **Real datasets** | [10 data cleaning lessons](04_real_datasets.ipynb) · [Donor report](04_real_10_report.ipynb) | [7 notebooks on Ukrainian data](practice/04_real_datasets/index.md) |
| **Data analysis** | [Overview of chapters 1–4 and a Dash application](intro_pandas.md) | [Data analytics patterns](reference/data_analytics.md) |
| **DuckDB and the data lake** | [10 SQL and data lake lessons](05_duckdb_data_lake.ipynb) · [Marta’s report](05_duckdb_10_report.ipynb) · [DuckDB overview](intro_duckdb.md) | [7 practice notebooks](practice/05_duckdb/index.md) · [Parquet and data lake reference](duckdb_parquet_datalake.md) |
| **Before dispatch** | [Data quality](05a_quality.ipynb) · [Reproducing a report](05b_replay.ipynb) | [Dispatch checklist](reference/dispatch.md) |
| **Streamlit** | [A dashboard from zero: filters, charts, cache, state, deployment](dashboards/streamlit.md) · [13 lessons](dashboards/index.md#streamlit-lessons) | [Streamlit reference](reference/streamlit.md) · [Bistro Analytics step by step](reference/streamlit_zero_to_hero.md) |
| **Dash** | [A dashboard from zero: Plotly, layout, callbacks, tests](dashboards/dash.md) · [12 lessons](dashboards/index.md#dash-lessons) | [Dash architecture](reference/dash_architecture.md) · [Bistro Analytics in Dash](reference/dash_zero_to_hero.md) · [Streamlit and Dash compared](dashboards/index.md) |
| **At the board meeting** | [Data ethics](06_ethics.ipynb) · [Data minimisation and CSV checks](06b_export.ipynb) · [Presenting findings](07_briefing.ipynb) · [How to present an A/B test in one minute](07b_research.ipynb) | [One report, three audiences](reference/board_brief.md) |
| **Capstone** | [Who gets the call before nine?](08_capstone.ipynb) · [Solomiia’s defence](08a_defence.ipynb) · [Defending a budget. One kopeck](08b_budget.ipynb) | [100-point assessment](reference/capstone.md) |
| **Epilogue** | [A long one, please](epilogue.md) | [Back to the first row](01_pandas_foundation.ipynb) |

Do you want to refresh your Python before the dashboards? [Decorators](https://nikoriak.dev/python-fundamentals/en/03_functions/05_decorators/) explains the syntax that caching in Streamlit is built on; [decorators as an architectural tool](https://nikoriak.dev/python-fundamentals/en/03_functions/06_decorators_architecture/) will help you understand how callbacks are registered.

The data is in [`data/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/data),
the code of the dashboards in [`projects/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects): `dash_api/` (the dashboard of the book's story), `dash_bread/` (the step-by-step guide), `nyc_taxi_dashboard/` (a data lake on DuckDB). The Streamlit dashboards live in their own repositories: [`streamlit-bread-dashboard`](https://github.com/NikoriakViktor/streamlit-bread-dashboard) and [`streamlit-restaurant-dashboard`](https://github.com/NikoriakViktor/streamlit-restaurant-dashboard).

## From a note to a decision. 11 pandas lessons { #pandas-route }

Each lesson runs on its own in Colab. Try answering Solomiia before running the code, then change one condition. Lessons 1–3 use short notes, 4–9 explore WFP and FAO data, and in lesson 10 you prepare a recommendation for the foundation. Lesson 11 goes deeper and returns to Anna’s conversation with Maksym.

1. [Series and Taras’s note](01_pandas_foundation.ipynb) — Which city does the number 32 belong to?
2. [A DataFrame for two products](01_pandas_02_dataframe.ipynb) — How do we find both bread and milk for one market?
3. [Indexes and first charts](01_pandas_03_index.ipynb) — Why does Kyiv have no change when we subtract January prices?
4. [CSV and the meaning of a row](01_pandas_04_csv.ipynb) — Are two entries on one date duplicates?
5. [Data types and missing values](01_pandas_05_missing.ipynb) — How do we distinguish a missing region from a missing price?
6. [Filtering with loc and query](01_pandas_06_filters.ipynb) — Why can even two rye bread prices be incomparable?
7. [Comparing regions with groupby](01_pandas_07_groupby.ipynb) — Where is bread most expensive and where did it rise most?
8. [Dates and incomplete periods](01_pandas_08_dates.ipynb) — Which months does a year label cover?
9. [Prices and exchange rates with merge and concat](01_pandas_09_merge.ipynb) — Why did joining exchange rates produce extra rows?
10. [A recommendation for Marta Petrivna](01_pandas_10_decision.ipynb) — Who is missing from the list of expensive markets?
11. [Time and memory for large tables](01_pandas_11_memory.ipynb) — What should we measure before loading a million rows?

## Where to start

Next: [Chapter 1. pandas](01_pandas_foundation.ipynb). It is Monday, Solomiia pulls up a chair beside Anna, and Marta Petrivna asks whether bread has become more expensive.

## Found a mistake?

Open an [issue on GitHub](https://github.com/NikoriakViktor/data-science-visualization/issues) or click ✏️ at the top of the page.

## License and citation

The text is under the [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) license: you may use it with a reference to the author (Viktor Nikoriak) and the book. The code is MIT.

```text
Nikoriak, V. (2026). Data Science and Visualization: from pandas to a Dash dashboard. https://nikoriak.dev/data-science-visualization/en/
```
