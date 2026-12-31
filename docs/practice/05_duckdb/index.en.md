# DuckDB SQL Exercises: 37 Practice Problems, Solutions

Revisit the lessons alongside the exercises · [2. DuckDB in memory and on disk](https://nikoriak.dev/data-science-visualization/en/05_duckdb_02_sql/) · [3. Window functions and thank-you cards](https://nikoriak.dev/data-science-visualization/en/05_duckdb_03_windows/) · [4. One report in pandas and DuckDB](https://nikoriak.dev/data-science-visualization/en/05_duckdb_04_pandas/) · [5. What CSV, Parquet and JSON preserve](https://nikoriak.dev/data-science-visualization/en/05_duckdb_05_formats/) · [7. From bronze to silver and quarantine](https://nikoriak.dev/data-science-visualization/en/05_duckdb_07_cleaning/) · [9. Star schema and gold data marts](https://nikoriak.dev/data-science-visualization/en/05_duckdb_09_star/)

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

## Order 417. The courier tapped twice

On Sunday evening order 416 was delivered and 417 was pending. On Monday at 08:03 the courier tapped Delivered for 417. The screen froze, so the courier tapped again at 08:04.

Before running the code, write down three answers. How many deliveries does Marta see at Sunday close? How many does dispatch see now? Which time should remain on order 417?

One in-memory DuckDB database is enough for the experiment. We save the state at the weekly cutoff in a separate table. A conditional update changes only a pending order.

```python
import duckdb

with duckdb.connect() as db:
    db.execute("CREATE TABLE live_orders (id INTEGER PRIMARY KEY, delivered_at TIMESTAMP)")
    db.execute("INSERT INTO live_orders VALUES (416, '2026-10-04 18:00'), (417, NULL)")
    db.execute("CREATE TABLE sunday_close AS SELECT * FROM live_orders")
    attempts = []
    for stamp in ["2026-10-05 08:03", "2026-10-05 08:04"]:
        changed = db.execute('''
            UPDATE live_orders SET delivered_at = ?
            WHERE id = 417 AND delivered_at IS NULL
            RETURNING id
        ''', [stamp]).fetchall()
        attempts.append(changed)

    history = db.execute("SELECT count(delivered_at) FROM sunday_close").fetchone()[0]
    current = db.execute("SELECT count(delivered_at) FROM live_orders").fetchone()[0]
    recorded = db.execute("SELECT delivered_at FROM live_orders WHERE id = 417").fetchone()[0]
    print(history, current, recorded)
    assert attempts == [[(417,)], []]
    assert (history, current) == (1, 2)
    assert str(recorded) == "2026-10-05 08:03:00"
```

“Why does `count(*)` give us two on Sunday?” Anna asked.

“There were already two orders. Only one had a delivery time. That’s why I used `count(delivered_at)`.”

Remove `AND delivered_at IS NULL` and rerun the entire cell. Which check fails first? Did the delivery count change? Did the first timestamp survive? Restore the condition and apply the same principle to a second attempt to issue a food parcel against one request.

## Where did 610 hryvnias go?

For this exercise Ihor confirmed that a comma in the till log separates hryvnias from kopiikas. Solomiia’s first rule tried to convert text to numbers without replacing the comma.

“I fixed the rule. Why is the total still 412.50?”

“Which file did you start the second run from?”

Before running the code, find the line after which order 2 is missing from the clean table. Predict whether changing the file format will bring the order back.

```python
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import duckdb

with TemporaryDirectory() as folder, duckdb.connect() as db:
    raw = Path(folder) / "orders.csv"
    raw.write_text('id,total\n1,412.50\n2,"610,00"\n3,n/a\n', encoding="utf-8")
    original = raw.read_bytes()
    db.execute("CREATE TABLE source_rows AS SELECT * FROM read_csv(?, all_varchar=true)", [str(raw)])

    def clean(expression):
        return db.sql(f'''
            WITH typed AS (
                SELECT id, try_cast({expression} AS DECIMAL(10,2)) AS amount
                FROM source_rows
            )
            SELECT id, amount FROM typed WHERE amount IS NOT NULL ORDER BY id
        ''').fetchall()

    first = clean("total")
    fixed = clean("replace(total, ',', '.')")
    assert first == [('1', Decimal('412.50'))]
    assert fixed == first + [('2', Decimal('610.00'))]
    assert clean("replace(total, ',', '.')") == fixed
    assert raw.read_bytes() == original
    print(sum(amount for _, amount in fixed))
```

“I started with a table that had already lost the second receipt. Going back to the source gave me 1,022.50 hryvnias. I still don’t know the amount on the third receipt.”

Both SQL expressions are fixed in the exercise. Keep user input out of those expressions. In a separate query, change the filter to `amount IS NULL` and check which ID to send back to Ihor for clarification.

## Two equal bills or one order twice?

Taras put two receipts for 200 UAH each in front of Solomiia. The IDs differed. The file repeated the first receipt and showed `n/a` for the third amount.

“I’ll use `sum(DISTINCT amount)`. Then it won’t count twice,” Solomiia suggested.

“Which dinner did you just cross out?” Taras pushed both receipts towards her.

“I can’t even tell which one. I recognised the amount and lost the order. I’ll check the IDs.”

Calculate the contribution by hand before running the code. Then imagine the partner reports a return on the first order. Each version covers **the entire day**. Duplicates within one version are exact copies. Conflicting records with the same ID would need a separate rule.

```python
from decimal import Decimal
import duckdb

def rebuild(db, version):
    db.execute('''
        CREATE OR REPLACE TEMP TABLE checked AS
        SELECT DISTINCT id, status, try_cast(raw AS DECIMAL(10,2)) AS amount
        FROM bronze WHERE version = ?
    ''', [version])
    db.execute("CREATE OR REPLACE TEMP TABLE silver AS SELECT * FROM checked WHERE amount > 0")
    db.execute('''
        CREATE OR REPLACE TEMP TABLE quarantine AS
        SELECT id, 'bad_total' AS reason FROM checked WHERE amount IS NULL OR amount <= 0
    ''')
    db.execute('''
        CREATE OR REPLACE TEMP TABLE gold AS
        SELECT round(sum(amount) * 0.01, 2) AS contribution
        FROM silver WHERE status = 'delivered'
    ''')
    assert db.sql("SELECT id FROM silver ORDER BY id").fetchall() == [(1,), (2,)]
    assert db.sql("SELECT * FROM quarantine").fetchall() == [(3, 'bad_total')]
    return db.execute("SELECT contribution FROM gold").fetchone()[0]

with duckdb.connect() as db:
    db.execute("CREATE TABLE bronze(version INTEGER, id INTEGER, status VARCHAR, raw VARCHAR)")
    for version, status in [(1, "delivered"), (2, "returned")]:
        db.executemany("INSERT INTO bronze VALUES (?, ?, ?, ?)", [
            (version, 1, status, "200"), (version, 1, status, "200"),
            (version, 2, "delivered", "200"), (version, 3, "delivered", "n/a")
        ])
    actual = [rebuild(db, v) for v in (1, 1, 2, 2)]
    assert actual == [Decimal("4.00")] * 2 + [Decimal("2.00")] * 2
    assert db.execute("SELECT count(*) FROM bronze").fetchone() == (8,)
    print(actual)
```

Each run here rebuilds tables for a single day. What would happen if the only incoming row were the return? Before replacing a day, reconstruct its full version from the previous log and the agreed corrections.

## Next

The notebooks go from simple to harder, so start with the first one, [First queries in DuckDB](01_first_queries.ipynb). After the last one comes the [Reference](../../reference/dash_architecture.md).
