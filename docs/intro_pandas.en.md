# Data Analysis with pandas: from a CSV to a Dash Dashboard

**In short.** Data analysis in Python goes like this: read the file, look at the table and clean it, group and compare, show it as a chart and state the conclusion in one sentence. This page shows the whole way on food prices in Ukraine, and at the end the result becomes a Dash dashboard.

Four chapters are behind you. Anna read the WFP and FAO files with pandas (Chapter 1), showed the answers in Matplotlib charts (Chapter 2), checked “is the exchange rate to blame?” in Seaborn and Plotly (Chapter 3) and cured the dirty files from the State Statistics Service, the ports and world prices (Chapter 4). This page brings that part of the book together in one overview: the route, the key results, a summary table of techniques — and a **Dash app** where Anna's story becomes a single screen for Marta Petrivna. If Chapters 1–4 are still ahead of you, start with [Chapter 1](01_pandas_foundation.ipynb) and come back here after Chapter 4.

Between the first table and the charts, Anna and Solomiia worked through [statistics, from averages to choosing a test](01a_statistics.ipynb). One question from those conversations returns here. Whom will we miss if we keep only complete rows?

This part uses real data about Ukraine: WFP food prices for 2014–2026 (112 thousand records from 27 markets — the oblast capitals and Kyiv), the hryvnia exchange rate, external debt, World Bank indicators, salaries from the State Statistics Service, daily port activity and prices in 71 countries.

!!! note "📖 The story"
    Remember [Solomiia’s two calls on Friday](01_pandas_foundation.ipynb)? Anna nearly kept only the last entry. Now, looking back over four chapters, Solomiia returns to the two questions **Marta Petrivna**, head of the **Bread Basket** charity, asked that first Monday.

    > “What happened to food prices in Ukraine over these years? And where should we take help first?”

    Marta Petrivna has five minutes between phone calls. She does not need a table of 112 thousand rows — she needs a **conclusion** she can trust, and an **action**. Anna has the WFP files, the hryvnia rate and a volunteer, **Taras**, who brings “raw” tables full of surprises.

    Solomiia writes the two questions on separate pages of her notebook. She leaves the rest of the second page blank.

The idea of storytelling comes from Cole Nussbaumer Knaflic's book *“Storytelling with Data: Let's Practice!”* (SWD). First the analyst **explores** the data (exploratory: opens a hundred “oysters” to find two “pearls”), then **explains** (explanatory: shows the audience only the pearls). Chapters 1–4 are exploration; the dashboard and the final conclusion for Marta Petrivna are explanation. The plot follows a **narrative arc**:

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;

    P["plot<br>Marta's question,<br>WFP files<br>(chapter 1)"] --> T["tension<br>National Average<br>disappears after 2017,<br>units differ"]
    T --> C["climax<br>oil ×6, the break of 2022,<br>prices alongside the rate<br>(chapters 2–3)"]
    C --> F["falling action<br>salaries, ports,<br>the world — we check<br>(chapter 4)"]
    F --> R["resolution<br>dashboard and Big Idea<br>for Marta<br>(Dash)"]

    class P step
    class T warning
    class C error
    class F step
    class R success
```

Each Colab button opens the first lesson of a chapter. To revisit a specific question, go straight to the example.

- **Which markets are missing?** Compare [the groups](01_pandas_07_groupby.ipynb) and [incomplete periods](01_pandas_08_dates.ipynb).
- **Did prices rise together?** Start with [a common baseline](02_matplotlib_03_index.ipynb), then check [the scatter plots](03_seaborn_04_pairplot.ipynb).
- **Could someone buy more bread on a salary?** [Join the tables by year](04_real_06_merge.ipynb) and [check the units](04_real_07_bread.ipynb).

| Step | Material | What we learn |
|---|---|---|
| 1 | [`01_pandas_foundation.ipynb`](01_pandas_foundation.ipynb) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/01_pandas_foundation.en.ipynb) | DataFrame, types and memory, `read_csv`, `loc`/`query`, `groupby`, dates and `resample`, `merge`/`concat` |
| 2 | [`02_matplotlib.ipynb`](02_matplotlib.ipynb) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/02_matplotlib.en.ipynb) | Figure and Axes, line / bar / histogram, subplots, styles |
| 3 | [`03_seaborn_plotly.ipynb`](03_seaborn_plotly.ipynb) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/03_seaborn_plotly.en.ipynb) | boxplot, correlation heatmap, “exchange rate ↔ prices” pairplot, the break of 2022, interactive Plotly |
| 4 | [`04_real_datasets.ipynb`](04_real_datasets.ipynb) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/04_real_datasets.en.ipynb) | a “dirty” State Statistics CSV, salary versus bread, `pivot`, ports and `resample`, world prices |

**Chapter 3. From chart to conclusion**

- [1. Scales and chart selection](https://nikoriak.dev/data-science-visualization/en/03_seaborn_plotly/)
- [2. Boxplot and violinplot](https://nikoriak.dev/data-science-visualization/en/03_seaborn_02_distributions/)
- [3. Heatmaps and correlations](https://nikoriak.dev/data-science-visualization/en/03_seaborn_03_heatmap/)
- [4. Pairplot and the exchange rate](https://nikoriak.dev/data-science-visualization/en/03_seaborn_04_pairplot/)
- [5. A calendar and two coins](https://nikoriak.dev/data-science-visualization/en/03_seaborn_05_trends/)
- [6. Interactive Plotly charts](https://nikoriak.dev/data-science-visualization/en/03_plotly_06_hover/)
- [7. Global prices and the donor report](https://nikoriak.dev/data-science-visualization/en/03_plotly_07_world/)

**Chapter 4. From file to decision**

- [1. Data cleaning in pandas in 10 lessons. CSV from Excel](https://nikoriak.dev/data-science-visualization/en/04_real_datasets/)
- [2. Ukrainian salary data in pandas. cp1251, melt and missing values](https://nikoriak.dev/data-science-visualization/en/04_real_02_salary/)
- [3. How to check WFP food prices in pandas before analysis](https://nikoriak.dev/data-science-visualization/en/04_real_03_prices/)
- [4. Filtering data in pandas with masks, loc and query](https://nikoriak.dev/data-science-visualization/en/04_real_04_filters/)
- [5. pandas groupby. How agg, transform and rank work](https://nikoriak.dev/data-science-visualization/en/04_real_05_groupby/)
- [6. pandas merge. How to avoid duplicates and lost rows](https://nikoriak.dev/data-science-visualization/en/04_real_06_merge/)
- [7. Purchasing power in Ukraine. Comparing wages and bread prices](https://nikoriak.dev/data-science-visualization/en/04_real_07_bread/)
- [8. pandas pivot, pivot_table and melt with World Bank and WFP data](https://nikoriak.dev/data-science-visualization/en/04_real_08_pivot/)
- [9. Time series in pandas. UTC, resample and Ukrainian ports](https://nikoriak.dev/data-science-visualization/en/04_real_09_ports/)
- [10. Large CSV files in pandas. How to verify and defend a report](https://nikoriak.dev/data-science-visualization/en/04_real_10_report/)
| 5 | `projects/dash_api/` | a Dash dashboard: a “📖 Data story” tab + 7 analysis tabs, filters, a market map, correlations |

The theory is in two reference guides: [**data analysis: patterns and thinking**](reference/data_analytics.md) (levels of analytics, “data = information + noise”, eight patterns — aggregation, filtering, grouping, comparison, time, space, relationships, distribution — the full cycle, typical mistakes, metrics) and [**Dash architecture**](reference/dash_architecture.md). This page gives the route through the part and the key results on real data.

**What you should already know:** lists and dictionaries, functions and `lambda`, classes and methods, files and CSV, modules and pip.

**After this part you will be able to:**

- load a CSV into pandas, look it over (`info`, `describe`) and filter the data;
- group and aggregate (`groupby` → Split-Apply-Combine), work with dates (`resample`);
- join sources (`merge`, `concat`) and reshape a table (`melt`, `pivot`);
- clean a “dirty” file: encoding, separators, missing values;
- build a chart in matplotlib, seaborn and Plotly, and choose which library fits which job;
- turn a chart into a story: a takeaway title, a grey context with one accent colour, a Big Idea in one sentence;
- run and read a Dash app: layout, callbacks, the data layer.

!!! info "Where the data comes from"
    The files in [`data/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/data) were downloaded in September 2026: **HDX** (Humanitarian Data Exchange) — WFP prices and markets, FAO exchange rates, World Bank indicators, port activity; **data.gov.ua** — State Statistics salaries. The exception is `donations_synthetic.csv`: the donations in it are made up, for study. Licences and descriptions are in [`data/README.md`](https://github.com/NikoriakViktor/data-science-visualization/blob/main/data/README.md). In Colab, the first cell of each notebook downloads the `data/` folder from the book's repository.

**Practical route:** [Pandas exercises](practice/01_pandas/index.md) → [Matplotlib](practice/02_matplotlib/index.md) → [Seaborn and Plotly](practice/03_seaborn_plotly/index.md) → [real datasets](practice/04_real_datasets/index.md). Then compare [Streamlit and Dash](dashboards/index.md).

## Quick reminder

1. How do you read a CSV with the `csv` module, and what does it return for each row?
2. How do you calculate the average of the values in a “city → price” dictionary without pandas?
3. What does `sorted(items, key=lambda x: x[1], reverse=True)` do?

??? success "Answers"

    1. `csv.reader` → a list of strings for each row; `csv.DictReader` → a dictionary per row. All values are strings, so you have to convert numbers yourself.
    2. `sum(prices.values()) / len(prices)`. With 112 thousand records and dozens of fields you would need many such loops — pandas does it with one operation on a column.
    3. It sorts the pairs by their second element, from largest to smallest — in pandas this is `sort_values(ascending=False)`.

## The data { #data }

!!! note "📖 The story"
    Before calculating anything, Anna opens the `data/` folder and does what any detective does at the scene: she **looks at what is there**. How many files, how many rows, what is what. Marta Petrivna's question is about prices, but to answer “why” we will also need the exchange rate, the ports and the salaries.

```python
import os

import pandas as pd

DATA_DIR = "data"
files = {
    "wfp_food_prices_ukr.csv": "WFP prices, Ukraine",
    "wfp_markets_ukr.csv": "WFP markets with coordinates",
    "exchange-rates_ukr.csv": "UAH/USD rate (FAO)",
    "external-debt_ukr.csv": "external debt (World Bank)",
    "poverty_ukr.csv": "poverty and social indicators (World Bank)",
    "global-market-monitor.csv": "Global Market Monitor (WFP)",
    "climate-change_ukr.csv": "World Bank indicators",
    "ukraine-daily-port-activity-data-and-shipment-estimates.csv": "port activity",
    "wfp_food_prices_global_2026.csv": "WFP prices, 71 countries, 2026",
}
for name, what in files.items():
    size_mb = os.path.getsize(os.path.join(DATA_DIR, name)) / 1e6
    rows = sum(1 for _ in open(os.path.join(DATA_DIR, name), encoding="utf-8")) - 1
    print(f"{what:48} {rows:>8,} rows  {size_mb:5.1f} MB")
```

```text
WFP prices, Ukraine                               112,259 rows   14.1 MB
WFP markets with coordinates                          268 rows    0.0 MB
UAH/USD rate (FAO)                                    431 rows    0.1 MB
external debt (World Bank)                          1,650 rows    0.2 MB
poverty and social indicators (World Bank)            382 rows    0.0 MB
Global Market Monitor (WFP)                        11,957 rows    3.0 MB
World Bank indicators                               1,405 rows    0.1 MB
port activity                                      42,288 rows    4.8 MB
WFP prices, 71 countries, 2026                    245,288 rows   32.0 MB
```

Plus the State Statistics salary table (`101-…-pr.csv` and `.xlsx`) — we work with it in chapter 4, because it is “dirty”.

## The analyst's pipeline

Each notebook is a step of one process: from a raw file to a decision. Note that the pipeline does not start with `read_csv` but with a **question** — and it ends not with a chart but with a **decision**. Following SWD, first find out the context: *who* the audience is (Marta Petrivna), *what* they need to decide (where to take the parcels), *how* you will show it to them (a one-page dashboard, a 3-minute talk). For details and examples of each step, see the [“Data analysis”](reference/data_analytics.md) reference guide (the sections on the full data analysis cycle and on how an analyst thinks).

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Q["question<br>how did the war change prices?"] --> L["load<br>read_csv, types"]
    L --> C["clean<br>missing values, encoding, units"]
    C --> T["transform<br>filter, groupby, merge, resample"]
    T --> V["visualize<br>matplotlib, seaborn, Plotly"]
    V --> D["dashboard<br>Dash: filters and tabs"]
    D --> R["decision<br>a conclusion with its limits"]
    R -.-> Q

    class Q decision
    class L,T step
    class C warning
    class V,D step
    class R success
```

In real life the longest step is **cleaning**. In this part it did not happen in an exercise but in the data itself — see the next section.

## Chapter 1. pandas { #pandas }

!!! note "📖 The story · the plot"
    The first thing Marta Petrivna wants to know is the simplest: “Is sugar more expensive this month than last month?” Anna could open the CSV in Excel and calculate the average for each city on a calculator. But there are 27 cities, dozens of products and more than a hundred months. She needs a tool that calculates “by group” with one command.

Start with a single [Series](01_pandas_foundation.ipynb). In a [DataFrame](01_pandas_02_dataframe.ipynb), each column is a Series and the rows share an index. The analyst's main operation is **Split-Apply-Combine**: split the data into groups, apply a function to each one, combine the result.

Here it is at work — the average sugar price in four oblast capitals on two dates:

```python
food = pd.read_csv(os.path.join(DATA_DIR, "wfp_food_prices_ukr.csv"), parse_dates=["date"])

sample = food.query(
    "commodity == 'Sugar' and unit == 'KG' and currency == 'UAH' "
    "and market in ['Kharkiv', 'Kyiv city', 'Lviv', 'Odesa'] "
    "and date in @dates",
    local_dict={"dates": pd.to_datetime(["2026-07-15", "2026-08-15"])},
)[["date", "market", "price"]]
print(sample.sort_values(["date", "market"]).to_string(index=False))
print(sample.groupby("date")["price"].mean().round(2))
```

```text
      date    market  price
2026-07-15   Kharkiv  29.08
2026-07-15 Kyiv city  31.38
2026-07-15      Lviv  30.30
2026-07-15     Odesa  30.09
2026-08-15   Kharkiv  29.44
2026-08-15 Kyiv city  32.81
2026-08-15      Lviv  31.37
2026-08-15     Odesa  30.72
date
2026-07-15    30.21
2026-08-15    31.08
Name: price, dtype: float64
```

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph SPLIT ["1. split: groupby('date') — two groups"]
        direction LR
        G1["2026-07-15<br>29.08 · 31.38 · 30.30 · 30.09"]
        G2["2026-08-15<br>29.44 · 32.81 · 31.37 · 30.72"]
    end
    subgraph APPLY ["2. apply: mean() in each group"]
        direction LR
        A1["120.85 / 4<br>= 30.21"]
        A2["124.34 / 4<br>= 31.08"]
    end
    subgraph COMBINE ["3. combine: one Series indexed by date"]
        direction LR
        C1["2026-07-15 → 30.21<br>2026-08-15 → 31.08"]
    end
    SPLIT --> APPLY --> COMBINE

    class G1,G2 step
    class A1,A2 warning
    class C1 success
```

`groupby` is lazy: until you call an aggregation (`mean`, `sum`, `agg`), it only remembers how to split the data. There are more details in [the groupby lesson](01_pandas_07_groupby.ipynb) and in the reference guide, [the “Grouping” pattern](reference/data_analytics.md#-33-grouping).

!!! tip "How Anna would say it to Marta Petrivna"
    Not “the mean of `price` by `date` is 30.21 and 31.08”, but: **“Sugar went up by 87 kopiikas on average in a month — from 30.21 to 31.08 UAH/kg; it is most expensive in Kyiv.”** A number with a unit, a direction and one detail that is easy to remember.

### “National Average” after 2017

!!! note "📖 The story · tension"
    Inspired by her first success, Anna wants to show “prices across Ukraine” for all the years — WFP publishes them as the **National Average** market. She builds a chart… and the line stops in 2017. Exactly when the most interesting part (2022) is still ahead. This is the first twist: **the data is not what it seems**.

WFP publishes the “price across Ukraine” as the **National Average** market — these are the rows without an oblast, `admin1.isna()`. Let's see which years they cover:

```python
national = food[food["admin1"].isna()]
regional = food[food["admin1"].notna()]
print("National Average:", national["date"].min().date(), "—", national["date"].max().date(), f"({len(national)} rows)")
print("regional markets:", regional["date"].min().date(), "—", regional["date"].max().date(), f"({len(regional):,} rows)")
print("Bread (wheat) at country level:", (national["commodity"] == "Bread (wheat)").sum())
```

```text
National Average: 2014-03-15 — 2017-12-15 (986 rows)
regional markets: 2014-03-15 — 2026-08-15 (111,273 rows)
Bread (wheat) at country level: 0
```

Since 2018 WFP publishes prices **for regional markets only**. A chart built on the National Average rows would stop in 2017 — and you would simply not see “the break of 2022”.

So in chapters 1–3 the national average is calculated as a **simple mean over all markets** — with the same Split-Apply-Combine. The work is split into four steps, and you can check each one separately. In notebook 2 these steps repeat, so they become the function `national_average`:

```python
# 1. The country average from WFP: only up to the end of 2017
official = food[food["admin1"].isna()]
# 2. Prices at markets after that date
later = food[food["date"] > official["date"].max()]
# 3. Our own average: for each date, product and unit
keys = ["date", "category", "commodity", "unit", "currency"]
calculated = later.groupby(keys, as_index=False)["price"].mean()
# 4. Label our rows and put them below the official ones
calculated["market"] = "National Average (calculated)"
national = pd.concat([official, calculated], ignore_index=True)

print("National Average:", national["date"].min().date(), "—", national["date"].max().date())
print(national.groupby("market").size().to_dict())
```

```text
National Average: 2014-03-15 — 2026-08-15
{'National Average': 986, 'National Average (calculated)': 3787}
```

### Which loaf would you buy?

“Thirty hryvnias at both bakeries. I’ll tell Taras to stop at the closer one.”

Anna turned over two price tags from their practice set. One read 500 g, the other 750 g.

Solomiia held her thumb over the weights.

“I read both prices correctly. How did I manage to promise Marta the same amount of bread?”

“Try putting a kilo and a half on each side of the scales.”

“Three small loaves or two large ones. Ninety hryvnias here, sixty there.” Solomiia picked up her pencil again. “I need the price for the same weight. Forty hryvnias a kilo for the larger loaf, sixty for the smaller one.”

“That’s the **unit price**. What if the old receipt just says ‘one loaf’?”

“I’ll leave the price per kilo blank until I find the weight.” She opened the milk file on her own. “And these litres and kilos need separate lines. I can’t convert them from the price tag alone.”

She texted Taras. “Could you get the weight in the photo too?”

“I’ll bring you the label. And the end piece.”

She smiled. She’d only told him once which part she liked.

!!! warning "Limits of this calculation"
    **Units.** The official “National Average” for rye bread (2014–2017) is the price of a **loaf** (`Loaf`), while regional markets since 2018 give the price of a **kilogram** (`KG`). The bread charts in the notebooks that take `commodity.str.contains('Bread')` compare different units and different kinds of bread after 2017 — before you draw a conclusion, filter by `unit`. In the same way, milk and sour cream appear both in `L` and in `KG`.

    **Market weights.** A simple mean over markets is not the same as an official index: Kyiv and Chernivtsi weigh the same, and the set of markets changes — for sugar it is 27 markets in 2014, 25 in 2015–2022 and 23 since 2023 (the series of occupied and front-line oblasts stop). This is enough for learning to analyse trends; for “country-level” conclusions, weight the markets or take State Statistics data. This is the “Pattern → Model → Limitation” chain from the [reference guide](reference/data_analytics.md#-24-pattern--model).

!!! tip "Section takeaway"
    **A Big Idea for yourself (not for Marta):** “The 'across Ukraine' series after 2017 is our own calculation, not an official number; I add this note to country-level conclusions.” An analyst who knows the limits of their data earns trust — and in a story, trust matters more than a beautiful chart.

## Chapter 2. matplotlib { #matplotlib }

!!! note "📖 The story · climax"
    Now Anna has a continuous series for 2014–2026. Marta Petrivna asks: “What went up the most?” You cannot compare potatoes (UAH/kg) with oil (UAH/L) directly — the units differ. Anna remembers a simple trick from everyday life: nobody compares a 2014 salary with a 2026 salary in hryvnias — people say “it grew 3 times”. The same works here: an **index, 2014 = 100**.

Matplotlib is a “low-level engine”: a **Figure** (the canvas) holds one or several **Axes** (coordinate systems), and everything is drawn with the methods `ax.plot`, `ax.bar`, `ax.hist`. The chapter goes through line, bar, histogram, subplots and styles on the same prices.

An example: how the prices of three basic products changed compared with 2014. The prices have different units (kg, L), so we compare **indexes** (2014 = 100) — one axis, one scale. The products are chosen so that their **unit stays the same** in all years (more about bread below):

```python
basket = {"Potatoes": "Potatoes", "Oil (sunflower)": "Sunflower oil", "Meat (pork)": "Pork"}
yearly = (
    national.query("currency == 'UAH' and commodity in @basket")
    .assign(рік=lambda d: d["date"].dt.year, місяць=lambda d: d["date"].dt.month)
    .groupby(["commodity", "рік"])
    .agg(ціна=("price", "mean"), місяців=("місяць", "nunique"))
    .query("місяців >= 6")                                    # 2018: December only — skip it
    .reset_index()
)
yearly["індекс"] = yearly["ціна"] / yearly.groupby("commodity")["ціна"].transform("first") * 100
print(yearly.pivot(index="рік", columns="commodity", values="індекс").round(0).to_string())
```

```text
commodity  Meat (pork)  Oil (sunflower)  Potatoes
рік                                              
2014             100.0            100.0     100.0
2015             125.0            179.0     101.0
2016             123.0            203.0     113.0
2017             162.0            213.0     146.0
2019             213.0            225.0     269.0
2020             212.0            231.0     246.0
2021             215.0            380.0     216.0
2022             264.0            435.0     228.0
2023             339.0            419.0     240.0
2024             323.0            397.0     494.0
2025             408.0            523.0     513.0
2026             412.0            608.0     380.0
```

<!-- en-only -->
The column names in this code stay in Ukrainian: `рік` = year, `місяць` = month, `ціна` = price, `місяців` = number of months, `індекс` = index. The charts below were saved from the Ukrainian page, so their labels are in Ukrainian too: the lines are potatoes, sunflower oil and pork.
<!-- /en-only -->

```python title="the chart (plt.show() in the notebook, saved to PNG here)"
import matplotlib.pyplot as plt

colors = {"Potatoes": "#2a78d6", "Oil (sunflower)": "#eb6834", "Meat (pork)": "#1baf7a"}
fig, ax = plt.subplots(figsize=(10, 4.5))
for commodity, group in yearly.groupby("commodity"):
    ax.plot(group["рік"], group["індекс"], color=colors[commodity], linewidth=2, marker="o", markersize=5,
            label=basket[commodity])
    ax.annotate(basket[commodity], (group["рік"].iloc[-1], group["індекс"].iloc[-1]),
                xytext=(6, 0), textcoords="offset points", va="center", fontsize=9, color="#52514e")
ax.axvline(2022, color="#9e9e9e", linestyle="--", linewidth=1)
ax.set_title("Prices of basic products in Ukraine, 2014 = 100 (yearly average, WFP)")
ax.set_ylabel("index, 2014 = 100")
ax.legend(frameon=False)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
```

![Price index for potatoes, sunflower oil and pork in Ukraine 2014–2026, 2014 = 100](img/bonus_pandas_price_index.png)

Over 2014–2026 oil became 6 times more expensive, pork 4 times, potatoes 3.8 times (5.1 times in 2025: 2026 is not complete yet, and potatoes get cheaper in summer). The rise speeds up after 2021–2022, but the different speeds are a question for diagnostic analytics (“why?”), not for the chart. The gap in 2018 is not a chart bug: that year the data has only December, and the filter `місяців >= 6` removed it.

### From a chart to a story: SWD principles { #swd }

The chart above is an **exploratory** one: three colours of equal brightness, and a title that describes *what* is shown, not *what follows from it*. It helped Anna find the pearl. But Marta Petrivna will look at it and ask: “So what?” The SWD book suggests a few steps:

| SWD principle | What we do with the chart |
|---|---|
| choose an effective visual | time → line; different units → an index on one axis (not two axes) |
| remove clutter | no top and right frame, no legend — labels right next to the lines |
| focus attention | one accent colour for the main thing, the rest is grey context |
| think like a designer | a takeaway title instead of a description |

We calculate the title from the data instead of writing it “from memory” — then it will not lie when the data is updated:

```python
last = yearly[yearly["рік"] == yearly["рік"].max()].set_index("commodity")["індекс"]
leader = last.idxmax()                                  # the product whose price rose the most
title = f"{basket[leader]} became {last[leader] / 100:.0f} times more expensive since 2014 — the most in the basket"
print(title)

fig, ax = plt.subplots(figsize=(10, 4.5))
for commodity, group in yearly.groupby("commodity"):
    is_hero = commodity == leader
    ax.plot(group["рік"], group["індекс"],
            color="#eb6834" if is_hero else "#b0b0b0",      # one accent, the rest is grey context
            linewidth=3 if is_hero else 1.5)
    ax.annotate(f"{basket[commodity]}: {group['індекс'].iloc[-1]:.0f}",
                (group["рік"].iloc[-1], group["індекс"].iloc[-1]), xytext=(6, 0),
                textcoords="offset points", va="center",
                color="#eb6834" if is_hero else "#808080")
ax.axvline(2022, color="#d0d0d0", linestyle="--", linewidth=1)
ax.set_title(title, loc="left")                          # a takeaway title, not a description
ax.spines[["top", "right"]].set_visible(False)           # remove the clutter
ax.set_ylabel("index, 2014 = 100")
fig.tight_layout()
```

```text
Sunflower oil became 6 times more expensive since 2014 — the most in the basket
```

![Price index 2014–2026: sunflower oil highlighted in orange, potatoes and pork in grey; a takeaway title](img/bonus_pandas_price_index_swd.png)

It is the same data, but now the eye goes first to the orange line, and the title already says what is wrong with it. The grey lines have not disappeared — they give context: “oil was not the only thing that got more expensive, but it is the leader”.

??? question "Check yourself"
    Marta Petrivna wants to understand **when** exactly oil broke away from the others. What would you change in the chart without adding new colours?

    ??? success "Answer"
        Label one moment right on the chart (`ax.annotate`) — for example, the jump from 2020 to 2021 (index 231 → 380) — and mention it in the title. A new colour would only scatter attention; a text annotation leads the eye where it needs to go.

## Chapter 3. seaborn and Plotly { #seaborn-plotly }

!!! note "📖 The story · “but why?”"
    Marta Petrivna looks at the orange oil line and asks the main question: “But why?” Taras says from the doorway: “It's all the dollar rate!” It sounds convincing — but Anna already knows that “sounds convincing” and “confirmed by data” are different things. It is time to move from descriptive analytics (“what happened”) to diagnostic analytics (“why”).

Three levels of visualization: **matplotlib** — full control, **seaborn** — statistics and style in one call (boxplot, heatmap, pairplot), **Plotly** — interactivity (hover, zoom, RangeSlider). The central part of [lesson four](03_seaborn_04_pairplot.ipynb) is the “prices ↔ UAH/USD rate” pairplot before and after 2022. Here is the correlation it shows, on fresh data:

```python
rates = pd.read_csv(os.path.join(DATA_DIR, "exchange-rates_ukr.csv"), usecols=["StartDate", "Months", "Value"], parse_dates=["StartDate"])
rates = rates.query("Months != 'Annual value' and StartDate >= '1996-01-01'")  # drop the yearly rows and the pre-hryvnia rate
rates = rates.rename(columns={"StartDate": "date", "Value": "uah_per_usd"})
rates["month"] = rates["date"].dt.to_period("M")

monthly = (
    national.query("currency == 'UAH' and commodity in ['Meat (pork)', 'Oil (sunflower)']")
    .assign(month=lambda d: d["date"].dt.to_period("M"))
    .pivot_table(index="month", columns="commodity", values="price")
    .reset_index()
    .merge(rates[["month", "uah_per_usd"]], on="month", how="inner")
)
monthly["era"] = monthly["month"].dt.year.map(lambda y: "before 2022" if y < 2022 else "since 2022")
corr = {epoch: part[["Meat (pork)", "Oil (sunflower)"]].corrwith(part["uah_per_usd"])
        for epoch, part in monthly.groupby("era")}
print(pd.DataFrame(corr).T.round(2))
print(monthly.groupby("era").size().to_dict(), "months")
```

```text
             Meat (pork)  Oil (sunflower)
before 2022         0.68             0.69
since 2022          0.78             0.43
{'before 2022': 82, 'since 2022': 49} months
```

From 2022 onwards the correlation with the exchange rate rose from 0.68 to 0.78 for pork and fell from 0.69 to 0.43 for oil. A shared trend can also produce a high [correlation](01i_causality.ipynb).

!!! tip "Section takeaway"
    “Taras, if all we knew were prices and exchange rates, which row would tell us what oil would have cost if the rate had stayed the same?”

## Chapter 4. Real data, real problems { #extra }

!!! note "📖 The story · checking from different sides"
    Before the meeting with Marta Petrivna, Anna asks herself uncomfortable questions. “Oil ×6” — is that a lot or a little, if salaries grew too? Is 2022 really a break, or just a coincidence? Is food in Ukraine cheap compared with the world? Taras brings new files — each with its own “illness”.

Four new sources — each with its own “illness” and its own pandas technique:

| Dataset | Problem | Technique | Result on real data |
|---|---|---|---|
| State Statistics salaries, 2000–2018 | cp1251, `;` around the line, thousands separated by a space, `…` and `х` | `encoding`, `str.split`, `melt`, `to_numeric(errors="coerce")` | Kyiv 2018 — UAH 13,542, 1.94 times more than Ternopil oblast |
| salary versus bread | two sources, different frequency | `groupby` by year + `merge` | 2014 — 619 loaves per salary, 2015 — 458, 2017 — 595 |
| World Bank indicators | “long” format (indicator, year, value) | `pivot` | population: peak of 52.35 million in 1993, 37.86 million in 2024 |
| ports, daily 2019–2026 | 42 thousand rows for 16 ports | `resample("YE")`, `resample("ME")` | exports in 2022 — 63% lower than in 2021 |
| WFP prices in 71 countries, 32 MB | a big file | `usecols`, filter, `median`, ranking | sugar: Ukraine is 4th of 40 for cheapness ($0.66/kg) |

The port data by month — with the same `resample`:

![Exports through Ukrainian ports, million tonnes per month, 2019–2026, with a mark at 24.02.2022](img/bonus_pandas_ports_export.png)

The last point, March 2026, is incomplete: the data ends on 27.03.

!!! tip "Section takeaway"
    Three independent sources tell one story: exports through the ports fell by 63% in 2022, prices rose faster after 2022, and the buying power of a salary “in loaves” goes up and down over the years (619 → 458 → 595). When different data points to the same conclusion, you can trust the story more than any single chart.

## The Dash application { #architecture }

!!! note "📖 The story · resolution"
    The notebooks are Anna's desk: there is a mess there, attempts, dead ends. You cannot show them to Marta Petrivna. She needs **one screen** where the story is told from start to finish, and where she can “dig deeper” if needed — choose her own product or oblast. That is a dashboard: an explanatory layer on top of the exploratory work.

**Dash** is a framework for analytical web apps in Python: the interface is described with Python objects (`html.Div`, `dcc.Graph`, `dcc.Dropdown`), and reactions to the user's actions are **callbacks**: functions that Dash calls when an input changes. Under the hood there are Flask (the server) and React (the browser). The theory is in the reference guide [“Dash architecture”](reference/dash_architecture.md). How to build such an app from scratch, step by step, is described in the [Dash and Plotly](dashboards/dash.md) and [Streamlit](dashboards/streamlit.md) instructions.

!!! note "The app's code"
    The full code is in [`projects/dash_api/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_api). It takes its data from the `data/` folder in the root of the repository.

How to run it:

```text
git clone https://github.com/NikoriakViktor/data-science-visualization.git
cd data-science-visualization
pip install -r requirements.txt
cd projects/dash_api
python app.py            # → http://localhost:8055
```

The structure of `projects/dash_api/`:

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    APP["app.py<br>Dash(), layout, start-up"] --> LAY["layouts/<br>main_layout, sidebar, tabs"]
    APP --> CB["callbacks/tabs_callbacks.py<br>3 callbacks"]
    CB --> REG["data_utils/registry.py<br>get_dataset: lru_cache cache"]
    LAY --> REG
    REG --> LOAD["data_utils/loader.py<br>read_csv, column checks"]
    CB --> PRE["data_utils/preprocessing.py<br>filters, grouping, correlation"]
    LOAD --> DATA[("data/*.csv")]
    CFG["config.py<br>paths, port, style"] -.-> APP
    CFG -.-> LOAD

    class APP decision
    class LAY,LOAD,PRE step
    class CB warning
    class REG success
    class DATA step
    class CFG step
```

- **The data is loaded once** — `get_dataset` caches the DataFrame (`functools.lru_cache`), and callbacks only filter and group it (the “read the CSV inside a callback” anti-pattern is explained in the reference guide, in the section on data flow in Dash).
- **Three callbacks for the whole app:** `update_unit_options` (product → available units), `render_tab` (the active tab + all filters → the tab content) and, in `callbacks/story.py`, the “Check it yourself” buttons in the story, which switch tabs.

```mermaid
sequenceDiagram
    participant U as user
    participant B as browser (React)
    participant S as Dash server (Flask)
    participant R as render_tab
    participant P as preprocessing
    U->>B: the “Product prices” tab, product Sugar
    B->>S: POST /_dash-update-component (tabs, filters)
    S->>R: render_tab("food", "Sugar", "KG", …)
    R->>P: get_food_timeseries(df, …)
    P-->>R: DataFrame by month
    R-->>S: html.Div with dcc.Graph
    S-->>B: JSON of components
    B-->>U: chart
```

The first tab is **“📖 Data story”** (`value="story"`): the dashboard opens not with filters but with a narrative. At the top is the Big Idea for Marta Petrivna, then the four steps of the narrative arc (plot → rising action → climax → resolution): 4 charts, each with a **takeaway title** calculated from the data, the SWD style (grey context, one accent colour, no legend and no grid) and a “So what?” block. At the end come Anna's recommendations and buttons to the analysis tabs, where you can check every conclusion yourself. The other tabs are **exploratory**: there the user chooses the product, oblast and period.

The “Product prices” tab — the median and mean over all markets, 2014–2026:

![Dash, the “Product prices” tab: sugar price over 2014–2026 and the median price by oblast](img/bonus_pandas_dash_food.png)

The “Prices and exchange rate” tab — the product price next to the UAH/USD rate and the correlation coefficient:

![Dash, the “Prices and exchange rate” tab: sugar versus the UAH/USD rate, r = 0.863](img/bonus_pandas_dash_correlation.png)

!!! tip "The Big Idea for Marta Petrivna"
    “First we deliver where bread prices rose the most,” Anna dictated.

    Solomiia opened the second page.

    “Suppose they handed out a month’s supply yesterday. And over here nobody’s answered in three days. Where do we go?”

    “Then perhaps to the ones who haven’t called back. Except… I don’t know anything about them either.”

    Marta Petrivna laid two forms side by side.

    “One is my call list. Taras signs the other when he takes the cargo. Which can we fill in?”

    Solomiia took the first. Alongside the steepest price rises she listed communities with missing data.

    “Now I know what to ask. How many parcels do you have left, and how many days will they last?”

    Anna crossed out “Route” and wrote **“Call list”**.

    > We’ll check stocks and requests with the communities before we send the van.

    Which oblasts exactly, you will work out yourself in the [“Try it yourself”](#practice) task: that is the piece of the story Anna is still missing.

    The SWD check: can Anna tell this in **3 minutes** without slides? If yes, the story is ready. If not, it is too early to draw a dashboard.

## Practice { #practice }

### A worked example: an index instead of two axes

!!! note "📖 The story"
    Taras shows Marta Petrivna the “Prices and exchange rate” tab: “You see, the lines go together!” Anna silently changes the scale of the right axis — and the lines move apart. The same data, the opposite impression. It is time to show a more honest way.

On the “Prices and exchange rate” tab the dashboard draws the price and the rate on **two vertical axes**. Such a chart is easy to “tune”: shift the scale of one axis and the lines come together or move apart, although the data is the same. A more honest alternative is to bring both series to a common base, as in [Matplotlib lesson 3](02_matplotlib_03_index.ipynb): an index, 2014 = 100.

```python
sugar = (
    national.query("commodity == 'Sugar' and unit == 'KG' and currency == 'UAH'")
    .assign(month=lambda d: d["date"].dt.to_period("M"))
    .groupby("month", as_index=False)["price"].mean()
    .merge(rates[["month", "uah_per_usd"]], on="month", how="inner")
)
base = sugar.iloc[0]
sugar["price, index"] = sugar["price"] / base["price"] * 100
sugar["rate, index"] = sugar["uah_per_usd"] / base["uah_per_usd"] * 100
print("base:", base["month"], f"| price {base['price']:.2f} UAH/kg | rate {base['uah_per_usd']:.2f}")
print(sugar.iloc[[0, -1]][["month", "price, index", "rate, index"]].round({"price, index": 0, "rate, index": 0}).to_string(index=False))
```

```text
base: 2014-03 | price 8.90 UAH/kg | rate 9.92
  month  price, index  rate, index
2014-03         100.0        100.0
2026-01         325.0        430.0
```

Now both series are on one scale of “how many times since the start”, and the conclusion does not depend on how the axes are set up. A takeaway title for such a chart: **“Sugar became 3.25 times more expensive, and the dollar 4.3 times: the price of sugar grew more slowly than the exchange rate”**.

### Change the example

1. In [the example with `yearly`](#matplotlib), replace the basket with `Milk`, `Eggs`, `Sugar`. Remember the units: `Eggs` are sold in tens — check `unit` before averaging.
2. The threshold `місяців >= 6` removes 2018 (December only). What will the chart show if you remove the threshold? Why would that be untrue?

### Try it yourself

Marta Petrivna is waiting for the last piece of the story: **whose stocks to check**. Calculate how the **price of bread in the oblasts** changed between 2021 and 2025: the yearly average price of `Bread (first grade flour)` in each oblast (`admin1`), the change in percent, and the top 5 oblasts by growth. One oblast — one row; sort with `sort_values`. Hint: `pivot_table(index="admin1", columns="рік", values="price")`, where `рік` is your year column.

**Change one condition.** The top region has a month’s supply. The sixth has two parcels for ten requests. What changes in your call list? What stays the same in the price table?

**How to check yourself:** the table contains only oblasts that have both years; percentages with one decimal place; explain why front-line oblasts may “drop out” of the comparison. At the end write a **takeaway title** in one sentence (for example, “Bread got more expensive fastest in …: +…% over 2021–2025”) — as if it were the first line of a message to Marta Petrivna.

### Find the bug { #find-bug }

Taras found an old “WFP price analysis” notebook on the internet and happily runs it on a fresh file. The fragment worked on data up to 2018. And now:

```python
key_foods = ["Bread (wheat)", "Potatoes", "Oil (sunflower)", "Milk"]
raw = pd.read_csv(os.path.join(DATA_DIR, "wfp_food_prices_ukr.csv"), parse_dates=["date"])
df_pairplot = (
    raw.query("commodity in @key_foods and admin1.isna() and currency == 'UAH'")
    .pivot_table(index="date", columns="commodity", values="price")
)
print(df_pairplot.columns.tolist(), df_pairplot.index.min().date(), df_pairplot.index.max().date())
try:
    df_pairplot[key_foods]
except KeyError as error:
    print("KeyError:", error)
```

```text
['Milk', 'Oil (sunflower)', 'Potatoes'] 2014-03-15 2017-12-15
KeyError: "['Bread (wheat)'] not in index"
```

The code is syntactically correct and worked for years. What changed — and why is this the most dangerous kind of mistake in analytics?

??? success "Answer"

    The **data** changed, not the code: in the fresh WFP file the “National Average” (empty `admin1`) exists only for 2014–2017, and there is no `Bread (wheat)` at the country level at all. `query` returns less than the author expects, `pivot_table` silently builds a table without a column, and the error explodes far from its cause — at `df_pairplot[key_foods]`.

    It is worse when nothing explodes: charts with `admin1.isna()` for other products **silently** stop in 2017. The code “works”, and the conclusion “prices after 2022” is drawn from data without 2022.

    The protection: check the data before the analysis — the date range, the presence of the categories you need, the number of rows after each filter (`assert len(df) > 0`, `df["date"].max()`). In the book's notebooks this is the “🆕 National Average” cell and a `print` of the range right after loading.

## Summary

| Concept | What to remember |
|---|---|
| DataFrame / Series | a table with columns of one type each, aligned by an index |
| `read_csv` | `usecols`, `parse_dates`, `encoding`, `sep` — read only what you need, with the right types at once |
| Inspection | `head`, `info`, `describe`, `isna().sum()` — understand first, then calculate |
| Filtering | `loc[mask]`, `query("…")`; `@variable` inside `query` |
| Split-Apply-Combine | `groupby(...)` → `mean`/`agg` → a new table; `transform` — a result of the same length |
| Dates | `.dt.year`, `to_period("M")`, `resample("ME")` on a `DatetimeIndex` |
| Joining | `merge` — like an SQL JOIN on a key; `concat` — “stack one under another” |
| Table shape | `melt` — wide → long; `pivot` / `pivot_table` — long → wide |
| Cleaning | encoding, separators, `to_numeric(errors="coerce")`, missing values are `NaN` |
| Visualization | matplotlib — control, seaborn — statistics, Plotly — interactivity; one axis, different units — an index |
| Dash | a layout of Python objects + callbacks; data — once at start-up |
| Data changes | check the range and the categories after each filter |
| A story from data (SWD) | context (who, what they decide) → Big Idea in one sentence → takeaway title, grey context + one accent |

### Check yourself

1. How does `groupby(...).mean()` differ from `groupby(...).transform("mean")`?
2. Why use `usecols` and `parse_dates` in `read_csv`?
3. When does `merge(how="inner")` lose rows, and how do you notice it?
4. Why use an index, not two axes, for prices with different units?
5. Why is data in Dash loaded at start-up and not inside a callback?
6. The code worked for years and suddenly gave “empty” charts. Where do you look for the cause?
7. Why is the title “Food prices, 2014–2026” worse than “Sunflower oil has become 6 times more expensive since 2014”?

??? success "Answers"

    1. `mean()` returns one value per group (a shorter table); `transform("mean")` returns the group value for **every** row (the same length) — handy for a share of the group or an index.
    2. Less memory and time (only the columns you need) and the right date type at once — no separate `pd.to_datetime`.
    3. When a key is present in only one table: rows without a match disappear. Compare `len` before and after, or use `merge(..., indicator=True)` and look at `left_only`/`right_only`.
    4. Two axes have two independent scales — you can set them so that the lines “match” or “move apart”. An index gives one scale: “how many times since the base”.
    5. A callback runs on every user action; reading a CSV each time is slow and pointless. The data is read once and cached, and the callback only filters.
    6. In the data: a new version of the file, changed categories, a series that stops. Check the date range and the number of rows after each filter.
    7. The first one only describes *what* is on the chart — the reader has to find the conclusion (and may find the wrong one). The second says straight away *what follows from it* and prepares the eye for the accent line. The title is the first thing the audience sees; in SWD, the main conclusion goes there.

### What's next

Taras found Solomiia at the printer. She had laid three lists on the table.

“Which one do I sign for the parcels?”

“The one with twelve addresses.”

“All three have twelve. The building I just got a call from is on this one. It’s missing from the other two.”

Solomiia took the pen back.

“I checked the count. Now I can’t tell which of these people I promised a delivery. Anna, do you remember which file we printed last?”

“No. Let’s retrace what we did after the last call. Here are two requests from one building. One was confirmed at eight. The other caller asked us to come tomorrow. Which one goes with Taras today?”

“The one confirmed for today. I’ll check the request IDs against the call log. And I’ll save the selection rule so we can run it again tomorrow.”

She opened a new cell. Each row in this small example holds the latest known status of one request. Predict the IDs before running it.

```python
import pandas as pd

requests = pd.DataFrame({
    "id": [41, 42, 43, 44],
    "day": ["Mon", "Tue", "Mon", "Mon"],
    "confirmed": [True, True, False, True],
})
today = "Mon"
route = requests.loc[
    requests["day"].eq(today) & requests["confirmed"], "id"
].sort_values()
assert route.tolist() == [41, 44]
```

“You just wrote a **query** against a table,” Anna said. “What if I ask for the people we need to call back?”

“I’ll keep today’s date and change the second condition to `~requests["confirmed"]`. That leaves number 43. I’ll make the call.”

Taras waited for her to hang up.

“Who’s on your list for tonight?”

“You. And I’ve already confirmed.”

In [Chapter 5](05_duckdb_data_lake.ipynb) Marta will ask for a report from the partners’ logs every Monday. We’ll express familiar operations in SQL, run the query in DuckDB and check the result with pandas.

- [DuckDB and the data lake](intro_duckdb.md) — an overview of Chapter 5: where to put data when CSV is no longer enough: Parquet, SQL over files, bronze / silver / gold layers. For classic databases (PostgreSQL), `pd.read_sql` connects both worlds.
- Reference guides: [data analysis — patterns and thinking](reference/data_analytics.md), [Dash architecture](reference/dash_architecture.md).

## Documentation and sources

- Opening lessons: [`01_pandas_foundation.ipynb`](01_pandas_foundation.ipynb), [`02_matplotlib.ipynb`](02_matplotlib.ipynb), [`03_seaborn_plotly.ipynb`](03_seaborn_plotly.ipynb), [`04_real_datasets.ipynb`](04_real_datasets.ipynb); data — [`data/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/data).
- pandas: [10 minutes to pandas](https://pandas.pydata.org/docs/user_guide/10min.html), [Group by: split-apply-combine](https://pandas.pydata.org/docs/user_guide/groupby.html), [Reshaping and pivot tables](https://pandas.pydata.org/docs/user_guide/reshaping.html), [Time series](https://pandas.pydata.org/docs/user_guide/timeseries.html), [Merge, join, concatenate](https://pandas.pydata.org/docs/user_guide/merging.html)
- Storytelling: Cole Nussbaumer Knaflic, *Storytelling with Data: Let's Practice!* (Wiley, 2019) — context and Big Idea (ch. 1), choosing a visual (2), removing clutter (3), focusing attention (4), takeaway titles and the narrative arc (5–6); website [storytellingwithdata.com](https://www.storytellingwithdata.com/)
- [Matplotlib](https://matplotlib.org/stable/users/index.html), [seaborn](https://seaborn.pydata.org/tutorial.html), [Plotly Express](https://plotly.com/python/plotly-express/), [Dash](https://dash.plotly.com/)
- Data: [HDX — Ukraine Food Prices (WFP)](https://data.humdata.org/dataset/wfp-food-prices-for-ukraine), [HDX — Ukraine](https://data.humdata.org/group/ukr), [data.gov.ua — average monthly salary by region](https://data.gov.ua/)
