# pandas Exercises: 41 Practice Problems with Solutions

**[Try a story warm-up](https://nikoriak.dev/data-science-visualization/en/practice/01_pandas/01_series_dataframe/)** “Lviv is first.” Taras reordered the cities and Solomiia nearly sent the wrong price. Anna asked what would survive a change of order.

**Story in code.** [Solomiia matches markets across two months](07_merge_concat.ipynb). The average bread price rose even though both shared markets stayed flat. What did she spot in Taras’s message?

**In short.** These are 41 pandas problems in seven notebooks: from creating a DataFrame to joining tables. Each one checks itself and has a solution. Go through them in order: you need filters for `groupby`, and `groupby` for dates.

Short notebooks for [Chapter 1](../../01_pandas_foundation.ipynb): each one has a quick reminder, an example on WFP data, a chart with one question and 5–6 tasks with an automatic check and a hidden solution. Open them in Colab or run them locally.

## When to try each exercise set

You can practise as you go. Save notebook 3 on memory for the end.

Notebook 1 — [1. Series and Taras’s note](../../01_pandas_foundation.ipynb) · [2. A DataFrame for two products](../../01_pandas_02_dataframe.ipynb) · [3. Indexes and first charts](../../01_pandas_03_index.ipynb)

Notebook 2 — [4. CSV and the meaning of a row](../../01_pandas_04_csv.ipynb) · [5. Data types and missing values](../../01_pandas_05_missing.ipynb)

Notebook 3 — [11. Time and memory for large tables](../../01_pandas_11_memory.ipynb)

Notebook 4 — [6. Filtering with loc and query](../../01_pandas_06_filters.ipynb)

Notebook 5 — [7. Comparing regions with groupby](../../01_pandas_07_groupby.ipynb)

Notebook 6 — [8. Dates and incomplete periods](../../01_pandas_08_dates.ipynb)

Notebook 7 — [9. Prices and exchange rates with merge and concat](../../01_pandas_09_merge.ipynb) · [10. A recommendation for Marta Petrivna](../../01_pandas_10_decision.ipynb)

## Open a notebook

- [Series and DataFrame](01_series_dataframe.ipynb): creating a Series and a DataFrame, `[]` vs `.loc`, alignment by labels. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/01_pandas/01_series_dataframe.en.ipynb)
- [read_csv and a first look](02_read_csv_first_look.ipynb): `usecols`, `parse_dates`, `nrows`, `info`, `describe`, `value_counts`, `isna`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/01_pandas/02_read_csv_first_look.en.ipynb)
- [Data types and memory](03_dtypes_memory.ipynb): `memory_usage(deep=True)`, `category`, `float32`, downcasting. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/01_pandas/03_dtypes_memory.en.ipynb)
- [Filtering: loc, query and boolean masks](04_filtering.ipynb): masks with `&`/`~`, `.loc[rows, columns]`, `.isin`, `.query`, changing data through `.loc`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/01_pandas/04_filtering.en.ipynb)
- [groupby and aggregations](05_groupby.ipynb): `size`, `mean`, named `agg`, `filter`, `transform`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/01_pandas/05_groupby.en.ipynb)
- [Dates: .dt and resample](06_dates.ipynb): `.dt`, `resample`, `pct_change`, duplicate dates. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/01_pandas/06_dates.en.ipynb)
- [merge and concat](07_merge_concat.ipynb): `merge` (inner/left/outer), the price in dollars, `concat`, correlation by product. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/01_pandas/07_merge_concat.en.ipynb)

## Next

The notebooks go from simple to complex, so start with the first one, [Series and DataFrame](01_series_dataframe.ipynb). After the last one comes the [practice for Chapter 2](../02_matplotlib/index.md).
