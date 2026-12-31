# DuckDB SQL Exercises: 37 Practice Problems, Solutions

**[Try a story warm-up](https://nikoriak.dev/data-science-visualization/en/practice/05_duckdb/03_window_functions/)** Marta Petrivna wants revenue after each trip. Anna returns a single total. “Where did the first trip go?”

**In short.** These are 37 problems on analytical SQL. No database server is needed: DuckDB works right in the notebook. The first four notebooks are about queries, the last three about storing data: Parquet, the bronze, silver, gold layers and a star schema.

Short notebooks for [chapter 5](../../05_duckdb_data_lake.ipynb). Each one has a quick reminder on the "Smachno" and "Taxi" logs (the same generator with seed 42 as in the chapter) and 5–6 tasks with automatic checks and a hidden solution. Each notebook works on its own, also in Colab. It writes files to a temporary folder and deletes them at the end.

- [First queries in DuckDB](01_first_queries.ipynb) — `duckdb.sql` over a DataFrame, `.df()` and `.fetchall()`, `count(DISTINCT …)`, the `?` parameter. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/05_duckdb/01_first_queries.en.ipynb)
- [Aggregations: GROUP BY, HAVING, PIVOT](02_group_by.ipynb) — reports by status, cuisine and district, the weekend share, `HAVING`, `PIVOT`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/05_duckdb/02_group_by.en.ipynb)
- [SQL window functions](03_window_functions.ipynb) — running revenue, `rank()` and `QUALIFY`, the three best couriers of a district, `lag`, a moving average. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/05_duckdb/03_window_functions.en.ipynb)
- [pandas and DuckDB together](04_pandas_duckdb.ipynb) — pandas code → SQL and back, `con.register`, an Arrow table, `nlargest` over a query result. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/05_duckdb/04_pandas_duckdb.en.ipynb)
- [Formats: CSV, Parquet and splitting into folders](05_formats.ipynb) — the size of CSV and Parquet, reading two columns, types in CSV, row groups, a Hive split. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/05_duckdb/05_formats.en.ipynb)
- [The data lake: bronze → silver](06_lake_layers.ipynb) — a profile of the raw logs, `TRY_CAST`, duplicates, clean and rejected rows, an idempotent write, a small gold data mart. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/05_duckdb/06_lake_layers.en.ipynb)
- [Star schema and gold data marts](07_star_schema.ipynb) — a date dimension, facts × dimensions, a data mart in Parquet, a report for Marta, `DELETE + INSERT` in a transaction. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/05_duckdb/07_star_schema.en.ipynb)

## Four requests from the pandas recap

Solomiia read two IDs out to Taras. Anna asked her to show that the same rule would give him a different list tomorrow. Write down the IDs for Monday and Tuesday first. Which request is still unconfirmed?

Run this in a fresh notebook with pandas and DuckDB. `FROM requests` reads the Python table, `WHERE` filters the requests and `SELECT id` returns their IDs. We supply the day in place of `?` at execution time.

```python
import duckdb
import pandas as pd

requests = pd.DataFrame({
    "id": [41, 42, 43, 44],
    "day": ["Mon", "Tue", "Mon", "Mon"],
    "confirmed": [True, True, False, True],
})
sql = """
    SELECT id FROM requests
    WHERE day = ? AND confirmed
    ORDER BY id
"""
with duckdb.connect() as db:
    db.register("requests", requests)
    for day, expected in [("Mon", [41, 44]), ("Tue", [42]), ("Wed", [])]:
        mask = requests["day"].eq(day) & requests["confirmed"]
        route = requests.loc[mask, "id"].sort_values().tolist()
        ids = [row[0] for row in db.execute(sql, [day]).fetchall()]
        assert ids == route == expected
        print(day, ids)
```

“So nobody’s waiting on Wednesday?” Taras asked.

“None of these four rows is for Wednesday. I still need to check whether we’ve received that day’s log.”

Adapt both filters for callbacks. Use `NOT confirmed` in SQL and `~requests["confirmed"]` in pandas. Change the expected lists to `[43]`, `[]`, `[]`. What mistake could slip through a check of the list length alone?

## Next

The notebooks go from simple to harder, so start with the first one, [First queries in DuckDB](01_first_queries.ipynb). After the last one comes the [Reference](../../reference/dash_architecture.md).
