# OLTP vs OLAP, Data Lake vs Warehouse: Examples in DuckDB

**Ten lessons in chapter 5**

- [1. One order and a whole month](https://nikoriak.dev/data-science-visualization/en/05_duckdb_data_lake/) — Why can one database find a receipt faster while another totals a month faster?
- [2. DuckDB in memory and on disk](https://nikoriak.dev/data-science-visualization/en/05_duckdb_02_sql/) — What will Ihor see when he opens the database in another process after the notebook closes?
- [3. Window functions and thank-you cards](https://nikoriak.dev/data-science-visualization/en/05_duckdb_03_windows/) — How do you calculate running revenue and keep every date?
- [4. One report in pandas and DuckDB](https://nikoriak.dev/data-science-visualization/en/05_duckdb_04_pandas/) — How do you compare reports when their districts appear in a different order?
- [5. What CSV, Parquet and JSON preserve](https://nikoriak.dev/data-science-visualization/en/05_duckdb_05_formats/) — Can you reconstruct the original till entry from a cleaned amount?
- [6. Data lakes and partitioning](https://nikoriak.dev/data-science-visualization/en/05_duckdb_06_partitions/) — How can you read October deliveries and skip irrelevant files?
- [7. From bronze to silver and quarantine](https://nikoriak.dev/data-science-visualization/en/05_duckdb_07_cleaning/) — Why did 180 rows disappear during cleaning and which ones should Ihor review?
- [8. Loading the same day twice](https://nikoriak.dev/data-science-visualization/en/05_duckdb_08_reload/) — How did the donation double without a single new order ID?
- [9. Star schema and gold data marts](https://nikoriak.dev/data-science-visualization/en/05_duckdb_09_star/) — How do you trace district revenue back to a single receipt?
- [10. Monday at 8:47](https://nikoriak.dev/data-science-visualization/en/05_duckdb_10_report/) — Do 42 rows prove the report includes all seven days for six districts?

Start with [SQL basics](#sql-basics), [joins, CTEs and windows](#sql-joins) or jump to [OLTP and OLAP](#oltp-olap), [the lake and warehouse](#data-lake) or [practice](#practice).

“I handed in the report yesterday,” Solomiia said. “This morning Marta Petrivna asked to see one order. I opened the data mart and spent five minutes looking for the order number.”

“What did one row stand for?”

“A day and a district. Oh. I grouped them that way myself.”

“If I gave you just the day’s total, could you reconstruct every receipt?”

“All my totals matched. But I don’t know which receipt to show Marta. Even if I guess the amount, I could pick somebody else’s.”

Anna wrote “240 hryvnias” and handed Solomiia a pencil.

“Split it into two receipts. Now try three.”

“Two at 120. Or three at 80. That’s how we checked the report! I need the table where every order has an ID.”

“What one row represents is called the **grain** of the table.”

“Then I’ll find Marta’s order by ID. And if Taras asks how often he stopped at a restaurant, I’ll first ask whether he could have picked up two orders in a single visit.”

Solomiia turned yesterday’s report over and wrote five orders on the back.

## SQL basics in five orders { #sql-basics }

SQL is a language for describing the data we want from tables. Open a blank Python notebook. If you need DuckDB, run `%pip install duckdb` in a separate cell. Then run the cells below in order. This example runs independently of the [chapter notebook](05_duckdb_data_lake.ipynb).

```python
import duckdb

db = duckdb.connect(":memory:")
db.execute("""
    CREATE TABLE shops (shop_id INTEGER PRIMARY KEY, district VARCHAR);
    INSERT INTO shops VALUES (1, 'Podil'), (2, 'Obolon');

    CREATE TABLE receipts (
        id INTEGER PRIMARY KEY,
        shop_id INTEGER,
        amount INTEGER,
        status VARCHAR
    );
    INSERT INTO receipts VALUES
        (101, 1, 120, 'delivered'),
        (102, 1, 200, 'cancelled'),
        (103, 2, 180, 'delivered'),
        (104, 1, 120, 'delivered'),
        (105, 3,  90, 'delivered');
""")
```

The database lives in memory. Rerun this cell to start fresh. The triple quotes hold SQL. `CREATE TABLE` defines columns, `INTEGER` means a whole number and `VARCHAR` means text. `INSERT INTO` adds rows. Amounts are in whole hryvnias. A `PRIMARY KEY` must be unique and cannot be null.

### One receipt

```python
print(db.execute("SELECT id, amount FROM receipts WHERE id = ?", [102]).fetchall())
```

“Two hundred hryvnias. Shall I add it to revenue?”

“What did you forget to ask?”

Add `status` after `amount`. `SELECT` picks columns, `FROM` names the table and `WHERE` keeps rows that match a condition. Python supplies 102 for `?` and `.fetchall()` returns a list. You should now see `[(102, 200, 'cancelled')]`.

### The two largest delivered orders

```python
print(db.sql("""
    SELECT id, amount FROM receipts
    WHERE status = 'delivered'
    ORDER BY amount DESC, id ASC
    LIMIT 2
""").fetchall())
```

“103 and 101. Why didn’t we get 104? It’s also 120.”

“Read what you wrote after the comma.”

`ORDER BY` sorts amounts from highest to lowest (`DESC`), breaking ties by increasing ID (`ASC`). `LIMIT 2` keeps the first two rows. Reverse the second direction and predict the result.

### What a row means now

```python
print(db.sql("""
    SELECT shop_id, count(*) AS orders, sum(amount) AS revenue
    FROM receipts
    WHERE status = 'delivered'
    GROUP BY shop_id
    HAVING count(*) >= 2
""").fetchall())
```

“Five receipts. I set the cancelled one aside. Four receipts gave me three restaurants. Why is there only one on screen?”

Remove the `HAVING` line and check the totals by hand. `WHERE` filters receipts before grouping. `GROUP BY` groups them by restaurant. `count(*)` counts rows, `sum(amount)` adds amounts and `AS` names the results. `HAVING` keeps groups with at least two deliveries. That leaves `[(1, 2, 240)]`.

### Where did 90 hryvnias go?

```python
print(db.sql("""
    SELECT count(*), sum(amount) FROM receipts WHERE status = 'delivered'
""").fetchall())

report = """
    SELECT s.district, count(*), sum(r.amount)
    FROM receipts AS r
    INNER JOIN shops AS s ON r.shop_id = s.shop_id
    WHERE r.status = 'delivered'
    GROUP BY s.district
    ORDER BY sum(r.amount) DESC
"""
print(db.sql(report).fetchall())
```

“Four deliveries worth 510. Podil has 240 and Obolon has 180. That makes 420. Anna, I didn’t round anything this time.”

“Which restaurant made order 105?”

`r` and `s` are short names for the tables. `ON` specifies which IDs to match. `INNER JOIN` keeps only matching pairs. Restaurant 3 is missing from the directory. `LEFT JOIN` keeps every receipt on the left and fills missing fields on the right with `NULL`.

```python
print(db.sql(report.replace("INNER JOIN", "LEFT JOIN")).fetchall())
print(db.sql("""
    SELECT r.id, r.shop_id, r.amount
    FROM receipts AS r LEFT JOIN shops AS s ON r.shop_id = s.shop_id
    WHERE r.status = 'delivered' AND s.shop_id IS NULL
""").fetchall())
```

`AND` requires both conditions to hold. Use `IS NULL` to find a missing value. Python displays it as `None`. The second query returns `[(105, 3, 90)]`. The primary key keeps each restaurant ID unique. With two matches, a single receipt could count twice.

“I’ll draw a third bar labelled ‘Unknown district’.”

“What if tomorrow you learn the restaurant is in Podil?”

“Then Podil will have 330 and the total will still be 510.”

### Three bars and a check

Install Matplotlib with `%pip install matplotlib` if needed. Start the axis at zero because we compare bar lengths. Label the unknown district in words so it stands out even in a black-and-white printout.

```python
import matplotlib.pyplot as plt

rows = db.sql(report.replace("INNER JOIN", "LEFT JOIN")).fetchall()
assert sum(n for _, n, _ in rows) == 4
assert sum(value for _, _, value in rows) == 510
labels = [name or "Unknown" for name, _, _ in rows]
fig, ax = plt.subplots(figsize=(6, 2.6))
bars = ax.barh(labels, [value for _, _, value in rows],
               color=["#19647E" if name else "#966115" for name, _, _ in rows])
ax.bar_label(bars, padding=4)
ax.invert_yaxis()
ax.set_xlim(0, 380)
ax.set_xlabel("UAH")
ax.set_title("Delivered orders by restaurant district")
fig.tight_layout()
plt.show()
```

**Try it.** Add restaurant 3 to the directory and rerun the query. Could you title the chart “Where our customers live”?

??? success "Check your answer"

    Run `db.execute("INSERT INTO shops VALUES (3, 'Podil')")` once. Now `db.sql(report).fetchall()` gives `[('Podil', 3, 330), ('Obolon', 1, 180)]`. A suitable title is “Revenue from delivered orders by restaurant district, UAH”. Neither table contains customer addresses.

## Four rows in, four rows out { #sql-joins }

“Anna, I’m thirty hryvnias over this time.”

“What did you add?”

“Tea. Marta Petrivna wanted to see what was in each order. I joined the list of items. I checked the row count like you said. Four.”

Anna moved her cup so Solomiia could spread the receipts out on the table.

“Show me those four.”

Keep using the same notebook. If you’re starting here, run the first cell in [SQL basics](#sql-basics). You only need `db` and `receipts`. The district exercise won’t affect the results.

### Two lines on one receipt

```python
db.execute("""
    CREATE OR REPLACE TEMP TABLE bill_lines (
        receipt_id INTEGER,
        line_no INTEGER,
        item VARCHAR,
        price INTEGER,
        PRIMARY KEY (receipt_id, line_no)
    );
    INSERT INTO bill_lines VALUES
        (101, 1, 'soup',  80),
        (101, 2, 'tea',   40),
        (103, 1, 'pizza', 180),
        (104, 1, 'salad', 120);
""")
```

In `receipts`, each row represents a whole order. In `bill_lines`, each row represents one item on a receipt. This is a **one-to-many relationship**. Receipt numbers repeat, but each pair `(receipt_id, line_no)` is unique. That’s a composite key. `receipt_id` refers to `receipts.id`. We haven’t declared a `FOREIGN KEY` constraint on this temporary table, so the database won’t check whether the receipt exists.

Before running the query, write down the receipt IDs you expect to see.

```python
joined = """
    SELECT r.id, r.amount, b.item, b.price
    FROM receipts AS r
    INNER JOIN bill_lines AS b ON b.receipt_id = r.id
    WHERE r.status = 'delivered'
"""
print(db.sql(joined + " ORDER BY r.id, b.line_no").fetchall())
print(db.sql(f"""
    SELECT count(*), count(DISTINCT id), sum(amount), sum(DISTINCT amount)
    FROM ({joined}) AS detail
""").fetchall())
```

| Receipt | Receipt total, UAH | Item | Item price, UAH |
|---|---:|---|---:|
| 101 | 120 | Soup | 80 |
| 101 | 120 | Tea | 40 |
| 103 | 180 | Pizza | 180 |
| 104 | 120 | Salad | 120 |

“Soup and tea. I added the whole 120 twice. That should give me 630. Why did I get 540?”

“Which receipt is missing from the table?”

“105. Its ninety hryvnias disappeared. That’s why I’m only thirty over.”

The second query returns `[(4, 3, 540, 300)]`. Four rows contain just three distinct IDs. `SUM(DISTINCT amount)` adds each **amount** once. The salad and the lunch with tea cost the same, so only one of two genuine 120 UAH receipts contributes to that sum.

### A subquery. What should we ask the restaurant for?

“I’ll ask them to send all the receipts again.”

“What if there were thirty thousand?”

```python
missing = """
    SELECT r.id, r.amount
    FROM receipts AS r
    WHERE r.status = 'delivered'
      AND NOT EXISTS (
          SELECT 1 FROM bill_lines AS b WHERE b.receipt_id = r.id
      )
    ORDER BY r.id
"""
print(db.sql(missing).fetchall())
```

The query in parentheses is a **subquery**. It refers to `r.id` from the outer query, making it a correlated subquery. Try 101. Does any line match? Yes, so `NOT EXISTS` excludes that receipt. Nothing matches 105, leaving `[(105, 90)]`. The 1 in `SELECT 1` is arbitrary. Only the existence of a row matters. The status filter excludes cancelled receipt 102.

### A CTE. Put the receipt back together first

“I want 101 to say ‘two items, total 120’. And for 105…”

“Zero?”

“I don’t know what was in it. I’ll leave it blank.”

```python
audit = """
    WITH per_receipt AS (
        SELECT receipt_id, count(*) AS n, sum(price) AS subtotal
        FROM bill_lines
        GROUP BY receipt_id
    )
    SELECT r.id, r.amount, p.n, p.subtotal
    FROM receipts AS r
    LEFT JOIN per_receipt AS p ON p.receipt_id = r.id
    WHERE r.status = 'delivered'
    ORDER BY r.id
"""
checks = db.sql(audit).fetchall()
print(checks)
expected = db.sql("""
    SELECT id, amount FROM receipts WHERE status = 'delivered' ORDER BY id
""").fetchall()
assert [(row[0], row[1]) for row in checks] == expected
assert sum(row[1] for row in checks) == 510
```

`WITH` names an intermediate result within one statement. This is a **CTE** (common table expression). To inspect it, keep `WITH per_receipt AS (...)` and replace the entire outer query with `SELECT * FROM per_receipt ORDER BY receipt_id`.

Now the right side has at most one row per receipt. `LEFT JOIN` retains 105 with two `None` values. A direct `LEFT JOIN` to individual items would keep 105 but still double 101. The first assertion checks every ID and amount against the original. The second checks the total.

### Window functions. How much of lunch was tea?

Marta Petrivna called back just as Solomiia was closing her laptop.

“Could you put each item’s share of the bill next to it?”

“I just got it all onto one row. Now I need both the soup and the tea again.”

Cover every row except those for 101. How much was the tea? How much was lunch? You need both numbers on the same row.

```python
shares = """
    WITH priced AS (
        SELECT receipt_id, line_no, item, price,
               sum(price) OVER (PARTITION BY receipt_id) AS subtotal,
               rank() OVER (
                   PARTITION BY receipt_id ORDER BY price DESC
               ) AS place
        FROM bill_lines
    )
    SELECT receipt_id, item, price, subtotal,
           round(100.0 * price / nullif(subtotal, 0), 1) AS pct,
           place
    FROM priced
    ORDER BY receipt_id, place, line_no
"""
print(db.sql(shares).fetchall())
```

`OVER` defines a window for the calculation. `PARTITION BY receipt_id` starts a separate calculation for each receipt. `GROUP BY` would collapse lunch into one row. Here both soup and tea carry the same 120 UAH subtotal. `NULLIF` turns a zero denominator into `NULL`.

“Tea is 33.3%. And pizza takes first place all by itself. I wasn’t comparing it with everyone’s lunch, was I?”

“Remove just `PARTITION BY receipt_id` from `rank()`. Where does the soup rank now?”

Soup moves from first to third. `ORDER BY price DESC` inside the window determines rank by price. The final `ORDER BY` arranges the displayed rows. With a tie, `rank()` assigns the same rank and skips the next place. Keep the sum window unordered so every row shows the full group total.

### Why the chart shows three receipts out of four

“Pizza is a hundred percent and so is salad. I’ll draw an empty bar for 105.”

“How much would you think I’d paid for it?”

Solomiia erased the title “Order value”. They had already checked the totals. Marta was asking about the contents.

```python
import matplotlib.pyplot as plt

def plot_mix():
    details = db.sql(shares).fetchall()
    verified = [rid for rid, amount, n, subtotal in db.sql(audit).fetchall()
                if subtotal == amount and amount > 0]
    fig, ax = plt.subplots(figsize=(7, 2.8))
    for y, rid in enumerate(verified):
        left = 0
        for key, item, price, subtotal, pct, place in details:
            if key != rid:
                continue
            width = 100 * price / subtotal
            ax.barh(y, width, left=left, height=0.65,
                    color="#15576C" if left == 0 else "#87421E")
            ax.text(left + width / 2, y, f"{item} {pct:g}%",
                    ha="center", va="center", color="white")
            left += width
    ax.set_yticks(range(len(verified)), [f"#{rid}" for rid in verified])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of receipt total (%)")
    ax.set_title(f"Item mix in {len(verified)} of {len(expected)} delivered orders")
    fig.tight_layout()
    plt.show()

plot_mix()
```

Each bar has the same length because the whole is 100% of one receipt. Length can’t tell you whether pizza cost more than salad. Colour separates adjacent items, which are labelled directly. Widths use unrounded values. The title tells you how many receipts made it into the chart. This example has no discounts or separate delivery fees. Matching totals check the arithmetic but can’t verify the name of each dish.

### Exercise. Two coffees

The restaurant sent a photo. Two coffees at 45 hryvnias each, on separate lines. Before adding them, predict what will happen to revenue, the number of bars and the two drinks’ ranks.

```python
db.execute("""
    INSERT INTO bill_lines VALUES
        (105, 1, 'coffee', 45), (105, 2, 'coffee', 45)
    ON CONFLICT DO NOTHING
""")
print(db.sql(missing).fetchall())
print(db.sql(shares).fetchall()[-2:])
plot_mix()
```

??? success "Check your answer"

    Revenue is still 510 UAH. The `missing` query returns an empty list. The chart has four bars. Both coffees have 50% and share first place. `ON CONFLICT DO NOTHING` lets you repeat the insert without duplicating a composite key. It won’t correct a wrong price in an existing row.

“Two identical coffees,” Anna said. “Shall we remove one?”

Solomiia slid the second cup across the table to her.

“Just try.”

**The task of the chapter.** A "Smachno + Taxi" data lake on synthetic data (330 thousand orders and 166 thousand rides for September and October 2026): from "dirty" CSV and JSON to data marts for a dashboard. The full walkthrough is in the [Practice](#practice) section.

**Notebook:** [`05_duckdb_data_lake.ipynb`](05_duckdb_data_lake.ipynb) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/05_duckdb_data_lake.en.ipynb)

**Practise SQL:** [seven DuckDB notebooks](practice/05_duckdb/index.md). When the data is prepared, compare the [Streamlit dashboard](dashboards/streamlit.md) and the [Dash dashboard](dashboards/dash.md): both can show the results of analytical queries.

## From five receipts to two months { #data }

[1. One order and a whole month](https://nikoriak.dev/data-science-visualization/en/05_duckdb_data_lake/)

**Try it yourself.** Taras needs the car’s current location and yesterday’s trip count. Which answer can a complete log for yesterday give him? State the cutoff time.

The snippets below come from separate lessons. Open the matching lesson and run it from the start. Each lesson generates its own practice data: 36 restaurants (6 cuisines × 6 districts of Kyiv), 60 couriers and drivers, food orders and taxi rides. The generator gets `np.random.default_rng(42)`: the same seed gives the same data, so the numbers in the notebook will match this page. These patterns are built in: there are 30% more orders at weekends, restaurants differ in popularity, the average check depends on the cuisine, and 90% of orders are delivered.

```python
rng = np.random.default_rng(42)
restaurants = make_restaurants()
drivers = make_drivers(rng)
orders = make_orders(restaurants, drivers, rng)
rides = make_rides(drivers, rng)

print(f"restaurants: {len(restaurants)}, couriers and drivers: {len(drivers)}")
print(f"orders: {len(orders):_}, taxi rides: {len(rides):_}".replace("_", " "))
print(orders.head(3).to_string())
```

```text
restaurants: 36, couriers and drivers: 60
orders: 329 894, taxi rides: 166 186
   order_id                  ts  order_date  restaurant_id  driver_id  customer_id  items   total     status
0         1 2026-09-01 09:00:00  2026-09-01             17          2         5856      2  243.34  delivered
1         2 2026-09-01 09:00:26  2026-09-01             36         11        30343      4  438.39  delivered
2         3 2026-09-01 09:00:28  2026-09-01             23         47         3959      4  325.10  delivered
```

| table | rows | key columns |
|---|---|---|
| `restaurants` | 36 | `restaurant_id`, `name`, `cuisine`, `district` |
| `drivers` | 60 | `driver_id`, `name`, `district`, `vehicle` (car / scooter / bicycle) |
| `orders` | 329 894 | `order_id`, `ts`, `order_date`, `restaurant_id`, `driver_id`, `customer_id`, `items`, `total`, `status` |
| `rides` | 166 186 | `ride_id`, `ts`, `ride_date`, `driver_id`, `from_district`, `to_district`, `distance_km`, `fare` |

## OLTP and OLAP. Who is waiting? { #oltp-olap }

“Remember when I nearly sent out a second courier?” Solomiia showed Anna two marks on the page. “At midnight the order was pending. At 8:03 it was delivered. Let’s always use the freshest data.”

“Even if Marta asks on Wednesday for another copy of Sunday’s report?”

“Then I’d count Monday’s delivery on Sunday… I’d fix my answer for dispatch and spoil Marta’s report.”

“Think of a till. What stays the same when you ring up the first sale in the morning?”

“Yesterday’s closing total. So I check the current status for dispatch. For Marta I keep a snapshot at the weekly cutoff or reconstruct the status from an event log. If all I have is the current status with no history, I can’t recover yesterday’s.”

**OLTP** (online transaction processing) handles day-to-day operations. The app can change the order status and record the delivery time in one transaction. Either both changes stick or neither does. Preventing double credit takes a separate rule allowing just one delivery record per order.

**OLAP** (online analytical processing) helps us compare and summarise data. Even the district query over our five receipts was analytical. One database can handle both workloads. Smachno runs heavy reports on a separate copy to free up resources for dispatch. Here are typical examples.

| | **OLTP**: transactions | **OLAP**: analytics |
|---|---|---|
| example | "create order No. 330 001", "mark as delivered" | "revenue by district over two months" |
| one query touches | a few rows | hundreds of thousands or millions of rows |
| number of queries | thousands per second, from many clients | a few per minute, from an analyst or a report |
| what matters | find and change a **row** fast, lose no change | read **a few columns** of the whole table fast |
| tool | PostgreSQL, MySQL, SQLite | DuckDB, ClickHouse, BigQuery, Snowflake |
| storage | **row-oriented**: record after record | **column-oriented**: column after column |

A simplified layout for three sample records on disk.

```mermaid
flowchart TB
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph ROW["row store: PostgreSQL, SQLite"]
        direction LR
        R1["1 · 412.50 · delivered · Podil"] --> R2["2 · 610.00 · delivered · Obolon"] --> R3["3 · 198.20 · cancelled · Podil"]
    end
    subgraph COL["column store: DuckDB, Parquet"]
        direction LR
        C1["order_id<br>1 · 2 · 3"] --> C2["total<br>412.50 · 610.00 · 198.20"] --> C3["status<br>delivered · delivered · cancelled"] --> C4["district<br>Podil · Obolon · Podil"]
    end
    Q["sum(total)"] -. "reads pages of rows" .-> ROW
    Q -. "reads only<br>the total column" .-> C2

    class R1,R2,R3 step
    class C1,C3,C4 step
    class C2 success
    class Q decision
```

A full row-store scan usually brings neighbouring fields into memory along with total. A column engine can read just total. Values of the same type compress well and can be processed in batches. Indexes and filters can change the read plan.

### We measure: the same GROUP BY

As the row database we take **SQLite**. It is built into Python (`import sqlite3`) and, like PostgreSQL, stores data as rows. The owner's report uses the same SQL for both databases:

```python
REPORT_SQL = """
SELECT r.district,
       count(*)                AS orders,
       round(sum(o.total), 2)  AS revenue,
       round(avg(o.total), 2)  AS avg_check
FROM orders AS o
JOIN restaurants AS r USING (restaurant_id)
WHERE o.status = 'delivered'
GROUP BY r.district
ORDER BY revenue DESC
"""

mem = duckdb.connect()                                   # DuckDB in memory
mem.sql("CREATE TABLE orders AS SELECT * FROM orders")
mem.sql("CREATE TABLE restaurants AS SELECT * FROM restaurants")

lite_rows = lite.execute(REPORT_SQL).fetchall()
duck_rows = mem.sql(REPORT_SQL).fetchall()
assert lite_rows == duck_rows, "the results must match"

t_lite = best_time(lambda: lite.execute(REPORT_SQL).fetchall())
t_duck = best_time(lambda: mem.sql(REPORT_SQL).fetchall())
for row in duck_rows:
    print(row)
print(f"SQLite (rows): {t_lite:.4f} s | DuckDB (columns): {t_duck:.4f} s | DuckDB is {t_lite / t_duck:.0f} times faster")
```

```text
('Pechersk', 96996, 28758575.03, 296.49)
('Podil', 48349, 17484853.42, 361.64)
('Holosiiv', 49521, 17096915.39, 345.25)
('Obolon', 37583, 15046466.34, 400.35)
('Darnytsia', 41078, 13504667.18, 328.76)
('Sviatoshyn', 23208, 8717125.98, 375.61)
SQLite (rows): 0.1013 s | DuckDB (columns): 0.0037 s | DuckDB is 28 times faster
```

“Thirty-one times faster! That goes on the slide.”

“Which query did you time?”

“This report. On this dataset. All right, I’ll put that in the title. And show both timings.”

### Two thousand inserts in one transaction

Each database gets 2,000 individual `INSERT` statements in one transaction, followed by 2,000 key lookups. Anna added `BEGIN TRANSACTION` and `COMMIT` so each database commits the inserts once. If an insert fails, `ROLLBACK` undoes the changes in that transaction.

```python
def oltp_inserts(execute, n=2000):
    for i in range(n):
        execute("INSERT INTO tiny VALUES (?, ?)", (i, 100.0 + i))


def oltp_lookups(execute, n=2000):
    for i in range(n):
        execute("SELECT total FROM tiny WHERE id = ?", (i,)).fetchall()

lite.execute("CREATE TABLE tiny (id INTEGER PRIMARY KEY, total REAL)")
mem.execute("CREATE TABLE tiny (id INTEGER PRIMARY KEY, total DOUBLE)")

timings = {}
for name, execute in [("SQLite", lite.execute), ("DuckDB", mem.execute)]:
    start = time.perf_counter()
    execute("BEGIN TRANSACTION")
    try:
        oltp_inserts(execute)
        execute("COMMIT")
    except Exception:
        execute("ROLLBACK")
        raise
    inserts = time.perf_counter() - start
    start = time.perf_counter()
    oltp_lookups(execute)
    timings[name] = (inserts, time.perf_counter() - start)
    assert execute("SELECT count(*), sum(total) FROM tiny").fetchone() == (2000, 2199000)
    print(f"{name}: 2000 INSERT = {inserts:.4f} s, "
          f"2000 SELECT = {timings[name][1]:.4f} s")
```

```text
SQLite: 2000 INSERT = 0.0019 s, 2000 SELECT = 0.0032 s
DuckDB: 2000 INSERT = 0.8610 s, 2000 SELECT = 0.8279 s
```

“What if dispatch had to wait until two thousand orders piled up?” Solomiia asked.

“What would you measure for them?”

“Time from tapping Delivered to confirmation of one update while other couriers are working. We haven’t tested that yet.”

Both databases run in memory and receive commands sequentially from Python. Compare inserts and lookups separately. The check after timing verifies the row count and total.

Ihor kept Smachno’s live operations in PostgreSQL. The fund runs reports in DuckDB on verified nightly copies. Solomiia labels each report with the time its data represents.

Taras sent her a photo of that same car park. Two cups stood on the bonnet.

> I’m actually here this time. Coming out?

She recognised her cup. For the first time, he’d written her nickname on it. “Solia.”

## DuckDB: an analytical database inside your program { #duckdb }

[2. DuckDB in memory and on disk](https://nikoriak.dev/data-science-visualization/en/05_duckdb_02_sql/)

**Try it yourself.** Create a temporary table called `scratch` alongside the regular `orders` table. Close the connection and reopen the file. Test your prediction with `SHOW TABLES`.

DuckDB is an **embedded** (in-process) analytical DBMS. Like SQLite, it works inside your Python process: no server, port, login or password. The database is either in memory or in a single `.duckdb` file. But inside there is a column-oriented vectorized engine for analytics and an SQL dialect close to PostgreSQL.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;

    subgraph SRV["PostgreSQL: client — server"]
        direction LR
        P1["Python<br>psycopg"] -- "network, port 5432" --> P2["PostgreSQL<br>server"] --> P3[("disk")]
    end
    subgraph EMB["DuckDB: inside the process"]
        direction LR
        D1["Python + duckdb<br>one process"] --> D2[(".duckdb file,<br>Parquet, CSV")]
    end

    class P1,D1 step
    class P2 decision
    class P3,D2 success
```

### Installation

=== "pip (your own computer)"

    ```bash
    pip install duckdb pyarrow pandas
    ```

    Check: `python -c "import duckdb; print(duckdb.__version__)"`. The examples on this page were run on DuckDB 1.5 and checked on 2.0.

=== "Google Colab"

    DuckDB is already installed in Colab, but the version may be older. The first cell of the notebook checks the versions **before** the import and installs only what is missing:

    ```python
    missing = [f"{name}>={'.'.join(map(str, version))}" for name, version in NEED.items()
               if (installed_version(name) or (0, 0)) < version]
    if missing:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", *missing], check=True)
    print("installed:", ", ".join(f"{name} {importlib.metadata.version(name)}" for name in NEED))
    ```

=== "DuckDB console"

    The separate program `duckdb` (like `psql` for PostgreSQL) comes from [duckdb.org](https://duckdb.org/docs/installation/): `duckdb smachno.duckdb` opens a database file, and then you write ordinary SQL. You do not need it for this part.

### The first query and a query to a DataFrame

`duckdb.sql(...)` runs SQL in the default database (in memory) and returns a **relation**, a lazy result object: the query runs when the result is needed (printing, `.df()`, `.fetchall()`). The main convenience in notebooks: in `FROM` you can write the **name of a variable** that holds a pandas DataFrame. DuckDB reads it directly, without copying (replacement scan).

```python
STATUS_SQL = """
SELECT status, count(*) AS orders, round(avg(total), 2) AS avg_check
FROM orders                      -- this is the pandas DataFrame from section 0
GROUP BY status
ORDER BY orders DESC
"""

duckdb.sql(STATUS_SQL)
```

```text
┌───────────┬────────┬───────────┐
│  status   │ orders │ avg_check │
│  varchar  │ int64  │  double   │
├───────────┼────────┼───────────┤
│ delivered │ 296735 │    339.05 │
│ cancelled │  23179 │    339.33 │
│ returned  │   9980 │    342.65 │
└───────────┴────────┴───────────┘
```

The result turns into familiar Python objects:

| method | what it returns | when to use it |
|---|---|---|
| `.df()` | pandas DataFrame | further analysis or a chart in pandas |
| `.fetchall()` | list of tuples | like `cursor.fetchall()` in psycopg |
| `.fetchall()[0][0]` | one value | one number: `count(*)`, `max(...)` |
| `.to_arrow_table()` | `pyarrow.Table` | pass to another columnar tool |

A single number is taken as `.fetchall()[0][0]`: the first row, its first column. In DuckDB 1.x the result also had `.fetchone()`, but 2.0 removed it; `.fetchall()` works in both versions.

```python
status_rel = duckdb.sql(STATUS_SQL)
status_df = status_rel.df()
status_rows = status_rel.fetchall()
total_orders = duckdb.sql("SELECT count(*) FROM orders").fetchall()[0][0]

print(type(status_df).__name__, status_df.shape)
print(status_rows)
print("total orders:", total_orders)
assert sum(row[1] for row in status_rows) == total_orders
```

```text
DataFrame (3, 3)
[('delivered', 296735, 339.05), ('cancelled', 23179, 339.33), ('returned', 9980, 342.65)]
total orders: 329894
```

### A database in a file and CREATE TABLE AS

`duckdb.connect("path.duckdb")` opens or creates a database in one file; the tables survive a restart. `CREATE TABLE … AS SELECT` (CTAS) creates a table with data at once and takes the types from the DataFrame. Money in the DataFrame is `float`, so in the database we replace it with the exact `DECIMAL(10, 2)` (like `numeric` in PostgreSQL): `SELECT * REPLACE (expression AS column)` takes all columns but replaces one.

```python
DB_PATH = LAB / "smachno.duckdb"


MONEY = {"orders": "total", "rides": "fare"}       # columns with hryvnias


def create_database(path):
    """A database file with four tables from DataFrames. Returns an open connection."""
    con = duckdb.connect(str(path))
    for name, df in [("orders", orders), ("restaurants", restaurants), ("drivers", drivers), ("rides", rides)]:
        columns = f"* REPLACE ({MONEY[name]}::DECIMAL(10, 2) AS {MONEY[name]})" if name in MONEY else "*"
        con.sql(f"CREATE OR REPLACE TABLE {name} AS SELECT {columns} FROM df")
    return con

con = create_database(DB_PATH)
con.close()                                     # closed: the data stays in the file

con = duckdb.connect(str(DB_PATH))              # opened again
print(con.sql("SHOW TABLES").fetchall())
print(f"file size: {DB_PATH.stat().st_size / 1e6:.1f} MB")
con.sql("DESCRIBE orders")
```

```text
[('drivers',), ('orders',), ('restaurants',), ('rides',)]
file size: 6.0 MB
┌───────────────┬───────────────┬─────────┬─────────┬─────────┬─────────┐
│  column_name  │  column_type  │  null   │   key   │ default │  extra  │
│    varchar    │    varchar    │ varchar │ varchar │ varchar │ varchar │
├───────────────┼───────────────┼─────────┼─────────┼─────────┼─────────┤
│ order_id      │ BIGINT        │ YES     │ NULL    │ NULL    │ NULL    │
│ ts            │ TIMESTAMP     │ YES     │ NULL    │ NULL    │ NULL    │
│ order_date    │ DATE          │ YES     │ NULL    │ NULL    │ NULL    │
│ restaurant_id │ BIGINT        │ YES     │ NULL    │ NULL    │ NULL    │
│ driver_id     │ BIGINT        │ YES     │ NULL    │ NULL    │ NULL    │
│ customer_id   │ BIGINT        │ YES     │ NULL    │ NULL    │ NULL    │
│ items         │ BIGINT        │ YES     │ NULL    │ NULL    │ NULL    │
│ total         │ DECIMAL(10,2) │ YES     │ NULL    │ NULL    │ NULL    │
│ status        │ VARCHAR       │ YES     │ NULL    │ NULL    │ NULL    │
└───────────────┴───────────────┴─────────┴─────────┴─────────┴─────────┘
```

Here the table name is put in with an f-string, and the data with the variable `df`. Table and column names cannot be passed as parameters, so we take them only from our own code, never from a user.

`CREATE TABLE … AS` stores a **copy** of the result, `CREATE VIEW` stores only the **text** of the query, which runs every time. We will need the view `delivered` (delivered orders with district and cuisine) and the table `daily` (revenue by day and district) later:

```python
DELIVERED_VIEW = """
CREATE OR REPLACE VIEW delivered AS
SELECT o.*, r.name AS restaurant, r.cuisine, r.district
FROM orders AS o
JOIN restaurants AS r USING (restaurant_id)
WHERE o.status = 'delivered'
"""
DAILY_TABLE = """
CREATE OR REPLACE TABLE daily AS
SELECT order_date, district, count(*) AS orders, round(sum(total), 2) AS revenue
FROM delivered
GROUP BY order_date, district
"""

con.sql(DELIVERED_VIEW)
con.sql(DAILY_TABLE)
print("delivered:", con.sql("SELECT count(*) FROM delivered").fetchall()[0][0])
print("rows in daily (61 days × 6 districts):", con.sql("SELECT count(*) FROM daily").fetchall()[0][0])
```

```text
delivered: 296735
rows in daily (61 days × 6 districts): 366
```

### `?` parameters, not f-strings

The rule from working with PostgreSQL applies here too: values from a user go **only as parameters**. In DuckDB you mark the place for a value with `?` (or `$name`) and pass the values as a list.

```python
def restaurant_orders_unsafe(con, name):
    """❌ The user's text becomes part of the SQL."""
    return con.sql(f"SELECT count(*) FROM delivered WHERE restaurant = '{name}'").fetchall()[0][0]


def restaurant_orders(con, name):
    """✅ The value travels apart from the SQL: quotes inside it do not matter."""
    return con.execute("SELECT count(*) FROM delivered WHERE restaurant = ?", [name]).fetchall()[0][0]

attack = "x' OR '1'='1"
print("honest query:       ", restaurant_orders(con, "Sushi Obolon"))
print("injection, f-string:", restaurant_orders_unsafe(con, attack), "← returned ALL orders")
print("injection, ?:       ", restaurant_orders(con, attack), "← there is no such restaurant")
```

```text
honest query:        10400
injection, f-string: 296735 ← returned ALL orders
injection, ?:        0 ← there is no such restaurant
```

`con.execute(sql, params)` returns the connection itself, like a cursor; `con.sql(sql, params=[...])` returns a relation. Both accept parameters.

### Friendly SQL: GROUP BY ALL, SUMMARIZE, PIVOT

DuckDB adds a few conveniences to standard SQL ([Friendly SQL](https://duckdb.org/docs/stable/sql/dialect/friendly_sql)):

| syntax | what it does |
|---|---|
| `GROUP BY ALL` | groups by all non-aggregated columns of `SELECT`, so you do not repeat them |
| `ORDER BY ALL` | sorts by all columns from left to right |
| `SELECT * EXCLUDE (a, b)` | all columns except the listed ones |
| `SELECT * REPLACE (expression AS a)` | all columns, but `a` is replaced with the expression |
| `FROM table_name` | short for `SELECT * FROM table_name` |
| `SUMMARIZE table_name` | an overview of all columns: min, max, unique, quartiles, share of `NULL` |
| `PIVOT … ON … USING …` | the values of a column become column names |

```python
CLASSIC_SQL = """
SELECT district, cuisine, count(*) AS orders
FROM delivered
GROUP BY district, cuisine
ORDER BY district, cuisine
"""
FRIENDLY_SQL = """
SELECT district, cuisine, count(*) AS orders
FROM delivered
GROUP BY ALL
ORDER BY ALL
"""

assert con.sql(CLASSIC_SQL).fetchall() == con.sql(FRIENDLY_SQL).fetchall()
print(con.sql(FRIENDLY_SQL).limit(4))
print(con.sql("FROM drivers SELECT * EXCLUDE (vehicle) LIMIT 3"))
```

The `assert` passed: both queries give the same rows, but in the second one you do not need to make sure that `GROUP BY` matches `SELECT`.

`SUMMARIZE` is the first thing people do with unfamiliar data (like `df.describe()` in pandas, but for all columns). Here is part of it:

```python
SUMMARY_SQL = """
SELECT column_name, column_type, min, max, approx_unique, null_percentage
FROM (SUMMARIZE orders)
"""
con.sql(SUMMARY_SQL)
```

```text
┌───────────────┬───────────────┬─────────────────────┬─────────────────────┬───────────────┬─────────────────┐
│  column_name  │  column_type  │         min         │         max         │ approx_unique │ null_percentage │
│    varchar    │    varchar    │       varchar       │       varchar       │     int64     │  decimal(9,2)   │
├───────────────┼───────────────┼─────────────────────┼─────────────────────┼───────────────┼─────────────────┤
│ order_id      │ BIGINT        │ 1                   │ 329894              │        305780 │            0.00 │
│ ts            │ TIMESTAMP     │ 2026-09-01 09:00:00 │ 2026-10-31 22:59:57 │        352224 │            0.00 │
│ order_date    │ DATE          │ 2026-09-01          │ 2026-10-31          │            60 │            0.00 │
│ restaurant_id │ BIGINT        │ 1                   │ 36                  │            37 │            0.00 │
│ driver_id     │ BIGINT        │ 1                   │ 60                  │            56 │            0.00 │
│ customer_id   │ BIGINT        │ 1                   │ 40000               │         37555 │            0.00 │
│ items         │ BIGINT        │ 1                   │ 6                   │             6 │            0.00 │
│ total         │ DECIMAL(10,2) │ 52.12               │ 2652.71             │         65373 │            0.00 │
│ status        │ VARCHAR       │ cancelled           │ returned            │             3 │            0.00 │
└───────────────┴───────────────┴─────────────────────┴─────────────────────┴───────────────┴─────────────────┘
```

`approx_unique` is an **approximate** estimate (the HyperLogLog algorithm): in fact there are 61 days and 36 restaurants. An exact count of unique values over millions of rows is expensive, and for an overview "close" is enough.

`PIVOT` is a report with "districts in rows, cuisines in columns", like `pivot_table` in the part ["Data analysis with pandas"](intro_pandas.md):

```python
PIVOT_SQL = """
PIVOT delivered
ON cuisine
USING count(*)
GROUP BY district
ORDER BY district
"""
con.sql(PIVOT_SQL)
```

```text
┌────────────┬─────────┬────────┬──────────┬───────┬───────┬────────┐
│  district  │ Borshch │ Burger │ Khinkali │ Pizza │ Sushi │ Veggie │
│  varchar   │  int64  │ int64  │  int64   │ int64 │ int64 │ int64  │
├────────────┼─────────┼────────┼──────────┼───────┼───────┼────────┤
│ Darnytsia  │    5290 │   7290 │     4938 │  5559 │  4039 │  13962 │
│ Holosiiv   │    5768 │  13558 │     5435 │ 11157 │  6289 │   7314 │
│ Obolon     │     972 │  12800 │     6884 │  4224 │ 10400 │   2303 │
│ Pechersk   │   24573 │  18485 │     8694 │  6134 │  3903 │  35207 │
│ Podil      │    2187 │  19846 │     3962 │  6559 │  8945 │   6850 │
│ Sviatoshyn │    1854 │   7201 │     3103 │  5466 │  4825 │    759 │
└────────────┴─────────┴────────┴──────────┴───────┴───────┴────────┘
```

### EXPLAIN and EXPLAIN ANALYZE

`EXPLAIN` shows the query **plan**. `EXPLAIN ANALYZE` runs the query and adds the real number of rows and the time of every step. You read the plan **from the bottom up**.

```python
def explain(con, sql, analyze=False):
    """Print the query plan (as text, like in the DuckDB console)."""
    prefix = "EXPLAIN ANALYZE " if analyze else "EXPLAIN "
    print(con.sql(prefix + sql).fetchall()[0][1])

explain(con, "SELECT district, sum(total) FROM delivered GROUP BY district")
```

```text
┌───────────────────────────┐
│       HASH_GROUP_BY       │
│    ────────────────────   │
│         Groups: #0        │
│    Aggregates: sum(#1)    │
│                           │
│        ~91,374 rows       │
└─────────────┬─────────────┘
┌─────────────┴─────────────┐
│         PROJECTION        │
│    ────────────────────   │
│          district         │
│           total           │
│                           │
│       ~106,992 rows       │
└─────────────┬─────────────┘
┌─────────────┴─────────────┐
│         HASH_JOIN         │
│    ────────────────────   │
│      Join Type: INNER     │
│                           │
│        Conditions:        ├──────────────┐
│      restaurant_id =      │              │
│        restaurant_id      │              │
│                           │              │
│       ~106,992 rows       │              │
└─────────────┬─────────────┘              │
┌─────────────┴─────────────┐┌─────────────┴─────────────┐
│          SEQ_SCAN         ││          SEQ_SCAN         │
│    ────────────────────   ││    ────────────────────   │
│           Table:          ││           Table:          │
│    smachno.main.orders    ││  smachno.main.restaurants │
│                           ││                           │
│   Type: Sequential Scan   ││   Type: Sequential Scan   │
│                           ││                           │
│        Projections:       ││        Projections:       │
│       restaurant_id       ││       restaurant_id       │
│           total           ││          district         │
│                           ││                           │
│          Filters:         ││                           │
│     status='delivered'    ││                           │
│                           ││                           │
│       ~109,965 rows       ││          ~36 rows         │
└───────────────────────────┘└───────────────────────────┘
```

At the bottom, two tables are scanned. From `orders` only the needed columns are read (**Projections**: `restaurant_id`, `total`), and the condition `status = 'delivered'` is checked right during the scan (**Filters**). Then come `HASH_JOIN` and `HASH_GROUP_BY`. Numbers with a tilde (`~106,992 rows`) are estimates of the planner. `EXPLAIN ANALYZE` gives facts instead. Here is the lower part of its output:

```text
┌─────────────┴─────────────┐┌─────────────┴─────────────┐
│         TABLE_SCAN        ││         TABLE_SCAN        │
│    ────────────────────   ││    ────────────────────   │
│           Table:          ││           Table:          │
│    smachno.main.orders    ││  smachno.main.restaurants │
│                           ││                           │
│   Type: Sequential Scan   ││   Type: Sequential Scan   │
│                           ││                           │
│        Projections:       ││        Projections:       │
│       restaurant_id       ││       restaurant_id       │
│           total           ││          district         │
│                           ││                           │
│          Filters:         ││                           │
│     status='delivered'    ││                           │
│                           ││                           │
│      Dynamic Filters:     ││           0.00s           │
│ optional: restaurant_id>=1││                           │
│        AND optional:      ││                           │
│      restaurant_id<=36    ││                           │
│                           ││                           │
│                           ││                           │
│                           ││                           │
│        296,735 rows       ││          36 rows          │
│           0.00s           ││          (0.00s)          │
└───────────────────────────┘└───────────────────────────┘
```

In fact there are 296 735 delivered rows, and the join and grouping took thousandths of a second. Note the **Dynamic Filters**: when DuckDB saw that `restaurant_id` in `restaurants` goes from 1 to 36, it added this filter to the scan of `orders` during execution.

## Window functions { #windows }

[3. Window functions and thank-you cards](https://nikoriak.dev/data-science-visualization/en/05_duckdb_03_windows/)

**Try it yourself.** A driver makes trips worth 40, 60 and 20 UAH. Write the running total after each. What should row four show if it’s another driver’s first trip worth 15 UAH?

`GROUP BY` **collapses** rows. A **window function** calculates over a group but **does not collapse**: every row stays in place and gets a new column, such as a running total, a place in a ranking or the value of the previous day.

```text
function(...) OVER (PARTITION BY district   -- a separate "window" for every district
                   ORDER BY order_date)    -- the order inside the window
```

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;

    A["366 rows of daily<br>day × district"] -- "GROUP BY district" --> B["6 rows<br>one per district"]
    A -- "sum(...) OVER<br>(PARTITION BY district)" --> C["366 rows<br>+ a column with the sum"]

    class A step
    class B decision
    class C success
```

**Running revenue:** with `ORDER BY` inside `OVER`, the sum goes from the start of the window to the current row.

```python
RUNNING_SQL = """
SELECT order_date, district, revenue,
       sum(revenue) OVER (PARTITION BY district ORDER BY order_date) AS running_revenue
FROM daily
WHERE district = 'Podil'
ORDER BY order_date
LIMIT 5
"""
con.sql(RUNNING_SQL)
```

```text
┌────────────┬──────────┬───────────────┬─────────────────┐
│ order_date │ district │    revenue    │ running_revenue │
│    date    │ varchar  │ decimal(38,2) │  decimal(38,2)  │
├────────────┼──────────┼───────────────┼─────────────────┤
│ 2026-09-01 │ Podil    │     275399.11 │       275399.11 │
│ 2026-09-02 │ Podil    │     274586.44 │       549985.55 │
│ 2026-09-03 │ Podil    │     266770.27 │       816755.82 │
│ 2026-09-04 │ Podil    │     268461.48 │      1085217.30 │
│ 2026-09-05 │ Podil    │     335834.64 │      1421051.94 │
└────────────┴──────────┴───────────────┴─────────────────┘
```

**Ranking inside a group and QUALIFY.** `rank() OVER (PARTITION BY district ORDER BY sum(total) DESC)` numbers the restaurants inside each district. Window functions run after `GROUP BY`, so you can write an aggregate inside `OVER`. To keep only the two leaders, PostgreSQL needs a subquery (window functions do not exist yet in `WHERE`), while DuckDB has **`QUALIFY`**, a `WHERE` for window functions:

```python
QUALIFY_SQL = """
SELECT district, restaurant, round(sum(total), 2) AS revenue,
       rank() OVER (PARTITION BY district ORDER BY sum(total) DESC) AS place
FROM delivered
GROUP BY district, restaurant
QUALIFY place <= 2
ORDER BY district, place
"""
con.sql(QUALIFY_SQL)
```

```text
┌────────────┬───────────────────┬───────────────┬───────┐
│  district  │    restaurant     │    revenue    │ place │
│  varchar   │      varchar      │ decimal(38,2) │ int64 │
├────────────┼───────────────────┼───────────────┼───────┤
│ Darnytsia  │ Veggie Darnytsia  │    3873930.55 │     1 │
│ Darnytsia  │ Sushi Darnytsia   │    2322271.40 │     2 │
│ Holosiiv   │ Burger Holosiiv   │    4177162.70 │     1 │
│ Holosiiv   │ Pizza Holosiiv    │    3808438.16 │     2 │
│ Obolon     │ Sushi Obolon      │    5995310.64 │     1 │
│ Obolon     │ Burger Obolon     │    3966158.23 │     2 │
│ Pechersk   │ Veggie Pechersk   │    9719047.68 │     1 │
│ Pechersk   │ Burger Pechersk   │    5691216.05 │     2 │
│ Podil      │ Burger Podil      │    6149695.70 │     1 │
│ Podil      │ Sushi Podil       │    5148001.76 │     2 │
│ Sviatoshyn │ Sushi Sviatoshyn  │    2758358.78 │     1 │
│ Sviatoshyn │ Burger Sviatoshyn │    2231567.10 │     2 │
└────────────┴───────────────────┴───────────────┴───────┘
  12 rows                                      4 columns
```

The notebook also has a version with the subquery `WITH ranked AS (...) SELECT … WHERE place <= 2`; an `assert` checks that the results are the same.

The execution order with windows: FROM → WHERE → GROUP BY → HAVING → **window functions** → **QUALIFY** → SELECT → ORDER BY → LIMIT.

| function | value for revenues 900, 700, 700, 500 |
|---|---|
| `row_number()` | 1, 2, 3, 4: different numbers, the order of equal ones is arbitrary |
| `rank()` | 1, 2, 2, 4: the same place, then a gap |
| `dense_rank()` | 1, 2, 2, 3: the same place, no gap |
| `lag(x)` / `lead(x)` | the value from the previous / next row of the window |
| `sum(x) OVER (ORDER BY …)` | running total |

!!! warning "QUALIFY and GROUP BY ALL"
    In DuckDB 1.5, `QUALIFY` does not work together with `GROUP BY ALL`: `Binder Error: Combining QUALIFY with GROUP BY ALL is not supported yet`. List the grouping columns explicitly in such queries.

**Day-to-day change:** `lag(revenue)` is the value of the previous row of the window. The day of the week comes from a list of names: `isodow` gives 1 for Monday … 7 for Sunday, and lists in DuckDB are numbered from 1.

```python
LAG_SQL = """
SELECT order_date, ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'][isodow(order_date)] AS weekday, revenue,
       revenue - lag(revenue) OVER (PARTITION BY district ORDER BY order_date) AS change
FROM daily
WHERE district = 'Podil'
ORDER BY order_date
LIMIT 8
"""
con.sql(LAG_SQL)
```

```text
┌────────────┬─────────┬───────────────┬───────────────┐
│ order_date │ weekday │    revenue    │    change     │
│    date    │ varchar │ decimal(38,2) │ decimal(38,2) │
├────────────┼─────────┼───────────────┼───────────────┤
│ 2026-09-01 │ Tue     │     275399.11 │          NULL │
│ 2026-09-02 │ Wed     │     274586.44 │       -812.67 │
│ 2026-09-03 │ Thu     │     266770.27 │      -7816.17 │
│ 2026-09-04 │ Fri     │     268461.48 │       1691.21 │
│ 2026-09-05 │ Sat     │     335834.64 │      67373.16 │
│ 2026-09-06 │ Sun     │     355476.20 │      19641.56 │
│ 2026-09-07 │ Mon     │     243428.98 │    -112047.22 │
│ 2026-09-08 │ Tue     │     248061.83 │       4632.85 │
└────────────┴─────────┴───────────────┴───────────────┘
```

The first day has no previous one, so `lag` gives `NULL`. The weekends are easy to see: on Saturday the revenue jumps by 67 thousand, on Monday it drops by 112.

## pandas and DuckDB { #pandas }

[4. One report in pandas and DuckDB](https://nikoriak.dev/data-science-visualization/en/05_duckdb_04_pandas/)

**Try it yourself.** Reconcile fares by driver. Swap two different amounts while keeping the drivers in place. Which check should fail? What changes if a driver has several trips?

DuckDB does not replace pandas, it complements it. The same report in two ways, over the same DataFrames:

```python
def report_pandas(orders, restaurants):
    delivered = orders[orders["status"] == "delivered"].merge(restaurants, on="restaurant_id")
    return (delivered.groupby("district")
            .agg(orders=("order_id", "count"), revenue=("total", "sum"), avg_check=("total", "mean"))
            .round(2).sort_values("revenue", ascending=False).reset_index())


def report_duckdb(orders, restaurants):
    return duckdb.sql(REPORT_SQL).df()       # orders and restaurants in SQL are these same DataFrames

by_pandas = report_pandas(orders, restaurants)
by_duckdb = report_duckdb(orders, restaurants)
pd.testing.assert_frame_equal(
    by_pandas.sort_values("district").reset_index(drop=True),
    by_duckdb.sort_values("district").reset_index(drop=True),
    check_dtype=False, check_exact=True,
)

t_pandas = best_time(lambda: report_pandas(orders, restaurants))
t_duckdb = best_time(lambda: report_duckdb(orders, restaurants))
print(by_duckdb.to_string(index=False))
print(f"pandas: {t_pandas:.4f} s | DuckDB over the same DataFrames: {t_duckdb:.4f} s")
```

```text
  district  orders     revenue  avg_check
  Pechersk   96996 28758575.03     296.49
     Podil   48349 17484853.42     361.64
  Holosiiv   49521 17096915.39     345.25
    Obolon   37583 15046466.34     400.35
 Darnytsia   41078 13504667.18     328.76
Sviatoshyn   23208  8717125.98     375.61
pandas: 0.0281 s | DuckDB over the same DataFrames: 0.0268 s
```

“Both show 240 hryvnias,” Anna said. “Enough?”

“Two receipts for 120 and three for 80 both add up to 240. The averages differ. I’ll check each district, order count, revenue and average bill.”

That’s what `assert_frame_equal` checks. Sorting both results by district first prevents a tie in revenue from making row order decide the test. Here the amounts and averages have already been rounded to two decimal places.

Both tools handled the log. Timings depend on the data and the machine. Solomiia will save the SQL query to run against new files and use `.df()` to get a small table for plotting.

| task | more convenient |
|---|---|
| joining several large tables, grouping, window functions | DuckDB (SQL) |
| data larger than memory, Parquet / CSV files on disk | DuckDB: reads files in chunks |
| a chart, a small transformation, machine learning | pandas |
| a report that an analyst who knows SQL will read | DuckDB |

**Apache Arrow** is a standard format of columnar data **in memory**. DuckDB, pandas, Polars and the Parquet libraries understand it the same way, so a table moves between them without row-by-row conversion (zero-copy, as far as the types allow):

```python
rides_arrow = con.sql("SELECT ride_id, ride_date, driver_id, distance_km, fare FROM rides").to_arrow_table()

print(type(rides_arrow).__name__, rides_arrow.num_rows, "rows")
print(rides_arrow.schema)
print(duckdb.sql("SELECT round(avg(fare), 2) AS avg_fare, round(avg(distance_km), 1) AS avg_km FROM rides_arrow"))
rides_back = rides_arrow.to_pandas()
print("back in pandas:", rides_back.shape)
```

```text
Table 166186 rows
ride_id: int64
ride_date: date32[day]
driver_id: int64
distance_km: double
fare: decimal128(10, 2)
┌──────────┬────────┐
│ avg_fare │ avg_km │
│  double  │ double │
├──────────┼────────┤
│   194.46 │    6.5 │
└──────────┴────────┘

back in pandas: (166186, 5)
```

The types survived: `ride_date` is `date32`, `fare` is `decimal128(10, 2)`. DuckDB reads an Arrow table by the variable name, just like a DataFrame.

## File formats: CSV, JSON, Parquet { #formats }

[5. What CSV, Parquet and JSON preserve](https://nikoriak.dev/data-science-visualization/en/05_duckdb_05_formats/)

**Try it yourself.** Trip code `007` became the number `7`. Where can you prove the original spelling? Read the code as text and check its length.

Analytical data often lives not in a database but in **files**: they are cheap to store, easy to hand over to another team and to read with any tool. DuckDB reads and writes them directly with SQL: `COPY … TO 'file' (FORMAT …)`, `read_csv`, `read_json`, `read_parquet`.

| | CSV | JSON (one line per record) | Parquet |
|---|---|---|---|
| look | text, row = record | text, row = object | binary, **column-oriented** |
| types | none: all text, types are guessed | numbers, strings, `null`; no dates | stored: `DATE`, `TIMESTAMP`, `DECIMAL`… |
| compression | none (or gzip of the whole file) | none | each column separately: dictionary, differences, Snappy / ZSTD |
| read 2 columns of 9 | read the whole file | read the whole file | only 2 columns |
| open in Excel / a text editor | yes | yes | no |
| what it is for | exchange with people and old systems | events, APIs, logs | analytics, data lake |

### Size and speed

```python
FILES = LAB / "files"
FILES.mkdir(exist_ok=True)
CSV_PATH = FILES / "orders.csv"
PARQUET_PATH = FILES / "orders.parquet"
ZSTD_PATH = FILES / "orders_zstd.parquet"


def write_formats(con):
    con.sql(f"COPY orders TO '{CSV_PATH}' (HEADER)")
    con.sql(f"COPY orders TO '{PARQUET_PATH}' (FORMAT PARQUET, ROW_GROUP_SIZE 20000)")
    con.sql(f"COPY orders TO '{ZSTD_PATH}' (FORMAT PARQUET, COMPRESSION ZSTD, ROW_GROUP_SIZE 20000)")

write_formats(con)
for path in [CSV_PATH, PARQUET_PATH, ZSTD_PATH]:
    print(f"{path.name:22} {path.stat().st_size / 1e6:6.1f} MB")
print(f"Parquet is {CSV_PATH.stat().st_size / PARQUET_PATH.stat().st_size:.1f} times smaller than CSV")
```

```text
orders.csv               22.4 MB
orders.parquet            6.8 MB
orders_zstd.parquet       3.7 MB
Parquet is 3.3 times smaller than CSV
```

ZSTD produced the smallest file in this run. Repeated values like `status` can use dictionary encoding and successive numbers can use delta encoding. File size alone can’t tell us which encoding the writer chose for each column.

```python
FILE_REPORT = """
SELECT status, count(*) AS orders, round(sum(total), 2)::DECIMAL(14, 2) AS revenue   -- the same type for CSV and Parquet
FROM {source}
GROUP BY ALL
ORDER BY ALL
"""


def report_from(con, source):
    return con.sql(FILE_REPORT.format(source=source)).fetchall()

csv_source, parquet_source = f"read_csv('{CSV_PATH}')", f"read_parquet('{PARQUET_PATH}')"
assert report_from(con, csv_source) == report_from(con, parquet_source)
t_csv = best_time(lambda: report_from(con, csv_source))
t_parquet = best_time(lambda: report_from(con, parquet_source))
for status, n, revenue in report_from(con, parquet_source):
    print(f"{status:10} {n:7} {revenue:>13} UAH")
print(f"CSV: {t_csv:.3f} s | Parquet: {t_parquet:.4f} s | Parquet is {t_csv / t_parquet:.0f} times faster")
```

```text
cancelled    23179    7865379.13 UAH
delivered   296735  100608603.34 UAH
returned      9980    3419616.11 UAH
CSV: 0.087 s | Parquet: 0.0029 s | Parquet is 30 times faster
```

Solomiia checked counts and totals by status before comparing timings. This report needs `status` and `total`. The files on disk stayed the same size. A CSV reader locates field boundaries in text and, in our example, infers types. Parquet stores the types and lets us read selected columns separately. In pandas that’s `pd.read_parquet(path, columns=["status", "total"])`. CSV’s `usecols` also shrinks the result, but the reader still scans the text. The timer here covers the entire query, including grouping.

### What is inside Parquet

```mermaid
flowchart TB
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;

    F["orders.parquet"] --> G0["row group 0<br>20,480 rows"]
    F --> G1["row group 1"]
    F --> GN["… group 16"]
    F --> M["footer: schema and types,<br>min / max of every column<br>in every group"]
    G0 --> C1["column order_id<br>compressed"]
    G0 --> C2["column order_date<br>min 2026-09-01, max 2026-09-05"]
    G0 --> C3["column total …"]

    class F decision
    class G0,G1,GN step
    class C1,C2,C3 step
    class M success
```

The file is divided into **row groups**, and a group into **column chunks**. At the end of the file there is metadata: the schema and statistics (min, max, number of `NULL`) for every column in every group. DuckDB shows them with the functions `parquet_schema` / `parquet_metadata`:

```python
SCHEMA_SQL = f"SELECT column_name, column_type FROM (DESCRIBE SELECT * FROM read_parquet('{PARQUET_PATH}'))"
ROW_GROUPS_SQL = f"""
SELECT row_group_id, row_group_num_rows AS rows, stats_min AS min_date, stats_max AS max_date
FROM parquet_metadata('{PARQUET_PATH}')
WHERE path_in_schema = 'order_date'
ORDER BY row_group_id
"""

print(con.sql(SCHEMA_SQL))
print(con.sql(ROW_GROUPS_SQL).limit(5))
print("row groups:", len(con.sql(ROW_GROUPS_SQL).fetchall()))
```

```text
┌───────────────┬───────────────┐
│  column_name  │  column_type  │
│    varchar    │    varchar    │
├───────────────┼───────────────┤
│ order_id      │ BIGINT        │
│ ts            │ TIMESTAMP     │
│ order_date    │ DATE          │
│ restaurant_id │ BIGINT        │
│ driver_id     │ BIGINT        │
│ customer_id   │ BIGINT        │
│ items         │ BIGINT        │
│ total         │ DECIMAL(10,2) │
│ status        │ VARCHAR       │
└───────────────┴───────────────┘
```

```text
┌──────────────┬───────┬────────────┬────────────┐
│ row_group_id │ rows  │  min_date  │  max_date  │
│    int64     │ int64 │  varchar   │  varchar   │
├──────────────┼───────┼────────────┼────────────┤
│            0 │ 20480 │ 2026-09-01 │ 2026-09-05 │
│            1 │ 20480 │ 2026-09-05 │ 2026-09-08 │
│            2 │ 20480 │ 2026-09-08 │ 2026-09-12 │
│            3 │ 20480 │ 2026-09-12 │ 2026-09-16 │
│            4 │ 20480 │ 2026-09-16 │ 2026-09-20 │
└──────────────┴───────┴────────────┴────────────┘

row groups: 17
```

All types survived, even `DECIMAL(10,2)`. DuckDB rounds the group size to 20 480 (a multiple of the vector of 2048). The data is sorted by time, so neighbouring groups share at most one border day.

### Projection pushdown and predicate pushdown

- **Projection pushdown**: read only the needed columns. In the scan plan you see the line `Projections`.
- **Predicate pushdown**: filter while reading (`Filters`), and **skip** completely the row groups where, according to `min`/`max`, the needed values cannot be.

```python
ONE_DAY_SQL = f"""
SELECT count(*) AS orders, round(sum(total), 2) AS revenue
FROM read_parquet('{PARQUET_PATH}')
WHERE order_date = DATE '2026-10-15'
"""

explain(con, ONE_DAY_SQL)
```

```text
┌─────────────┴─────────────┐
│        READ_PARQUET       │
│    ────────────────────   │
│         Function:         │
│        READ_PARQUET       │
│                           │
│     Projections: total    │
│                           │
│          Filters:         │
│  order_date='2026-10-15': │
│           :DATE           │
│                           │
│        ~65,978 rows       │
└───────────────────────────┘
```

```python
all_groups = con.sql(f"SELECT count(*) FROM ({ROW_GROUPS_SQL})").fetchall()[0][0]
groups = con.sql(f"SELECT count(*) FROM ({ROW_GROUPS_SQL}) WHERE min_date <= '2026-10-15' AND max_date >= '2026-10-15'").fetchall()[0][0]
day_orders, day_revenue = con.sql(ONE_DAY_SQL).fetchall()[0]
print(f"15 October: {day_orders} orders, {day_revenue} UAH | row groups that may contain this day: {groups} of {all_groups}")
```

```text
15 October: 4898 orders, 1653786.18 UAH | row groups that may contain this day: 1 of 17
```

“If Parquet labels each group with its dates, 15 October will always be in one group,” Solomiia decided.

Anna borrowed two envelopes of receipts from Taras. One said “1–14 October”, the other “15–31”. She moved the receipt for the first of the month into the second envelope and the one for the last day into the first.

“Now both labels have to say ‘1–31’,” Solomiia said. “I know the receipt for the fifteenth is still in the second one. But how do I prove that from the labels?”

“What if you’d arrived a minute later and seen only the envelopes?”

“I’d have to open both. The bounds let me rule out groups that can’t match. I still have to check whether the date is actually there.”

This is **row group pruning** using statistics. Test Solomiia’s idea. We’ll write another copy ordered by `hash(order_id)` to mix the dates. Predict what will happen to the number of candidate groups and to the day’s total.

```python
mixed_path = PARQUET_PATH.with_name("mixed.parquet")
con.sql(f"""
    COPY (SELECT * FROM read_parquet('{PARQUET_PATH}')
          ORDER BY hash(order_id), order_id)
    TO '{mixed_path}' (FORMAT PARQUET, ROW_GROUP_SIZE 20000)
""")
mixed_stats = ROW_GROUPS_SQL.replace(str(PARQUET_PATH), str(mixed_path))
mixed_day = ONE_DAY_SQL.replace(str(PARQUET_PATH), str(mixed_path))
bounds = con.sql(mixed_stats).fetchall()
candidates = sum(lo <= '2026-10-15' <= hi for _, _, lo, hi in bounds)
assert con.sql(mixed_day).fetchall() == [(day_orders, day_revenue)]
print(f"{groups}/{all_groups} -> {candidates}/{len(bounds)}")
```

This run gave us `1/17 → 17/17`. Both files returned 4,898 orders totalling 1,653,786.18 UAH on 15 October. The query includes every status, even cancellations. Revenue from delivered orders needs another filter.

`Projections: total` identifies the column for the sum, while the filter needs `order_date`. We counted groups that **could** contain the date. This experiment doesn’t measure bytes actually read from disk.

“I’ll sort the taxi trips by date for weekly reports too,” Solomiia said. “And before I recommend it to Ihor, I’ll check the group bounds in his files.”

### CSV: types are guessed

CSV has no types. `read_csv` (synonym: `read_csv_auto`) reads the beginning of the file and **guesses** the delimiter, header and types (sniffing):

```python
SNIFF_SQL = f"DESCRIBE SELECT * FROM read_csv_auto('{CSV_PATH}')"
con.sql(SNIFF_SQL).select("column_name, column_type")
```

```text
┌───────────────┬─────────────┐
│  column_name  │ column_type │
│    varchar    │   varchar   │
├───────────────┼─────────────┤
│ order_id      │ BIGINT      │
│ ts            │ TIMESTAMP   │
│ order_date    │ DATE        │
│ restaurant_id │ BIGINT      │
│ driver_id     │ BIGINT      │
│ customer_id   │ BIGINT      │
│ items         │ BIGINT      │
│ total         │ DOUBLE      │
│ status        │ VARCHAR     │
└───────────────┴─────────────┘
```

Almost everything was guessed, because DuckDB wrote the file itself. But `total` was `DECIMAL(10,2)` in the database, and it came back from CSV as `DOUBLE`: in text, `412.50` is just a number with a dot, and the money type was lost. With other people's files it can be worse: `"0501234567"` becomes a number and loses the zero, and the date `03.10.2026` stays text. Then you set the types explicitly, `read_csv('f.csv', types = {'phone': 'VARCHAR'})`, or read everything as text (`all_varchar = true`) and convert it yourself, as in the section [Medallion architecture](#medallion).

### JSON and many files at once

Events from apps and APIs arrive as **JSON**, usually one object per line (NDJSON, JSON Lines):

```python
JSON_PATH = FILES / "rides.json"


def write_rides_json(con):
    con.sql(f"COPY (SELECT * FROM rides LIMIT 1000) TO '{JSON_PATH}' (FORMAT JSON)")

write_rides_json(con)
with open(JSON_PATH, encoding="utf-8") as f:
    print(f.readline().strip())
print(con.sql(f"DESCRIBE SELECT * FROM read_json_auto('{JSON_PATH}')").select("column_name, column_type"))
```

```text
{"ride_id":1,"ts":"2026-09-01 00:00:22","ride_date":"2026-09-01","driver_id":22,"from_district":"Obolon","to_district":"Darnytsia","distance_km":4.6,"fare":174.64}
┌───────────────┬─────────────┐
│  column_name  │ column_type │
│    varchar    │   varchar   │
├───────────────┼─────────────┤
│ ride_id       │ BIGINT      │
│ ts            │ TIMESTAMP   │
│ ride_date     │ DATE        │
│ driver_id     │ BIGINT      │
│ from_district │ VARCHAR     │
│ to_district   │ VARCHAR     │
│ distance_km   │ DOUBLE      │
│ fare          │ DOUBLE      │
└───────────────┴─────────────┘
```

Each record in this JSON repeats the field names. DuckDB inferred dates from text and assigned `DOUBLE` to `fare`. Comparing this file’s size with the earlier CSV would be misleading. This one contains trips and the CSV contains orders.

The pattern `*` in the path reads **all** matching files as one table, and `filename = true` adds a column with the file name:

```python
def write_rides_by_month(con):
    for month in (9, 10):
        con.execute(f"COPY (SELECT * FROM rides WHERE month(ride_date) = {month}) "
                    f"TO '{FILES / f'rides_2026_{month:02}.parquet'}' (FORMAT PARQUET)")


GLOB_SQL = f"""
SELECT parse_filename(filename) AS file, count(*) AS rides, round(sum(fare), 2) AS revenue
FROM read_parquet('{FILES}/rides_*.parquet', filename = true)
GROUP BY ALL
ORDER BY ALL
"""

write_rides_by_month(con)
con.sql(GLOB_SQL)
```

```text
┌───────────────────────┬───────┬───────────────┐
│         file          │ rides │    revenue    │
│        varchar        │ int64 │ decimal(38,2) │
├───────────────────────┼───────┼───────────────┤
│ rides_2026_09.parquet │ 81358 │   15819638.53 │
│ rides_2026_10.parquet │ 84828 │   16496549.48 │
└───────────────────────┴───────┴───────────────┘
```

This is already a step towards a data lake: **a table is a folder with files**, not an object inside a database.

## Data lake { #data-lake }

[6. Data lakes and partitioning](https://nikoriak.dev/data-science-visualization/en/05_duckdb_06_partitions/)

**Try it yourself.** Dispatch reads a month of trips. Compare folders by month and by trip ID. For a hundred trips in one month, how many files must you open with one file per partition?

Taras handed the envelopes back to Solomiia. On one of them he’d written “Friday, 7 pm” in place of the dates.

“Where?”

“That little cinema. You said the walk home from there was exactly one conversation long.”

“Then get tickets for six,” she said. “I’d like to take the long way home.”

After Taras left, Solomiia opened the September report again.

“Remember those 180 rows on September first? A hundred duplicates and eighty set aside. I was going to keep just the clean table. How would we test our new decimal comma rule on the very rows it was meant to rescue?”

“Where will you look?”

“In quarantine for the reason we rejected them, then in the original file for the entries themselves. I’ll keep the previous report too, so I can show Marta what changed.”

A **data lake** holds original files and processed datasets. In a **data warehouse**, the team agrees on what rows mean and how tables relate. In our project a SQL view exposes the fact data directly over lake files. The same delivery can appear in both places without a second physical copy.

“So where would I look for the receipt?”

“You tell me.”

“In the facts by order ID. In the mart for the daily total. And if the order disappeared during cleaning, I’d check quarantine and the original file.”

| | **data warehouse** | **data lake** | **lakehouse** |
|---|---|---|---|
| what it stores | cleaned tables with a strict schema | any files: raw and clean, CSV, JSON, Parquet, images | files in a lake + a layer of tables on top |
| schema | **schema-on-write**: checked when writing | **schema-on-read**: the reader applies the schema | the table schema is in metadata, the files are Parquet |
| where the data is | inside a DBMS | folders on disk or in object storage (S3) | object storage |
| strength | reliable SQL reports | cheap, any format, "keep everything" | both worlds: cheap storage and transactions |
| risk | expensive, slow to add new sources | a "data swamp": nobody knows what is where and whether to trust it | more complex infrastructure |
| examples | PostgreSQL as a warehouse, Snowflake, BigQuery | Parquet folders + DuckDB / Spark | Apache Iceberg, Delta Lake, DuckLake |

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph W["data warehouse"]
        W1["ETL: clean"] --> W2[("tables with a schema<br>inside the DBMS")] --> W3["SQL reports"]
    end
    subgraph L["data lake"]
        L1["copy as is"] --> L2[("folders with files<br>CSV, JSON, Parquet")] --> L3["the reader<br>applies the schema"]
    end
    subgraph H["lakehouse"]
        H1["Parquet files<br>in the lake"] --> H2["table format:<br>schema, versions, transactions"] --> H3["SQL engines:<br>DuckDB, Spark, Trino"]
    end

    class W1,W3,L1,L3,H1,H3 step
    class W2 decision
    class L2 warning
    class H2 success
```

### Schema-on-write versus schema-on-read

A table with types and constraints (as in PostgreSQL) does not let a bad row in. A file accepts anything, so you have to check when reading:

```python
RAW_CSV = FILES / "raw_sample.csv"
RAW_TEXT = """order_id,total,status
1,412.50,delivered
2,"610,00",Delivered
3,n/a,delivered
4,-50,cancelled
"""
STRICT_TABLE = """
CREATE OR REPLACE TABLE strict_orders (
    order_id INTEGER PRIMARY KEY,
    total    DECIMAL(10, 2) NOT NULL CHECK (total > 0),
    status   VARCHAR CHECK (status IN ('delivered', 'cancelled', 'returned'))
)
"""

con.sql(STRICT_TABLE)
con.execute("INSERT INTO strict_orders VALUES (?, ?, ?)", [1, 412.50, "delivered"])
try:
    con.execute("INSERT INTO strict_orders VALUES (?, ?, ?)", [4, -50, "cancelled"])
except duckdb.ConstraintException as error:
    print("schema-on-write:", str(error).splitlines()[0])

RAW_CSV.write_text(RAW_TEXT, encoding="utf-8")       # a file does not care what is in it
print("schema-on-read, everything as text:")
print(con.sql(f"SELECT * FROM read_csv('{RAW_CSV}', all_varchar = true)"))
print(con.sql(f"SELECT order_id, total, TRY_CAST(total AS DECIMAL(10, 2)) AS total_typed FROM read_csv('{RAW_CSV}', all_varchar = true)"))
```

```text
schema-on-write: Constraint Error: CHECK constraint failed on table strict_orders with expression CHECK((total > 0))
schema-on-read, everything as text:
┌──────────┬─────────┬───────────┐
│ order_id │  total  │  status   │
│ varchar  │ varchar │  varchar  │
├──────────┼─────────┼───────────┤
│ 1        │ 412.50  │ delivered │
│ 2        │ 610,00  │ Delivered │
│ 3        │ n/a     │ delivered │
│ 4        │ -50     │ cancelled │
└──────────┴─────────┴───────────┘

┌──────────┬─────────┬───────────────┐
│ order_id │  total  │  total_typed  │
│ varchar  │ varchar │ decimal(10,2) │
├──────────┼─────────┼───────────────┤
│ 1        │ 412.50  │        412.50 │
│ 2        │ 610,00  │          NULL │
│ 3        │ n/a     │          NULL │
│ 4        │ -50     │        -50.00 │
└──────────┴─────────┴───────────────┘
```

The database refused to write `-50` at once. The file accepted everything: `"610,00"` with a comma, `n/a`, `Delivered` with a capital letter. `TRY_CAST` converts, and where it fails it gives `NULL` instead of an error (a plain `CAST` would fail on the very first `n/a`). Note that `-50` was converted successfully: the type is right, but the value is impossible. Checking the **type** and checking a **rule** are two different things. A lake stores everything, so **cleaning is a separate step** of the pipeline.

### Hive partitioning and partition pruning

**Partitioning** means that the data of one table is laid out into folders by the value of a column. In Hive style the folder name is `column=value`, and `COPY … (PARTITION_BY (...))` lays out the data itself:

```python
LAKE = LAB / "lake"
BY_MONTH = LAKE / "orders_by_month"
LAKE.mkdir(exist_ok=True)


def write_partitioned(con):
    con.sql(f"""
        COPY (SELECT *, year(order_date) AS year, month(order_date) AS month FROM orders)
        TO '{BY_MONTH}' (FORMAT PARQUET, PARTITION_BY (year, month, status), OVERWRITE_OR_IGNORE)
    """)


def tree(root, limit=12):
    """Print the files under root: path relative to root and size. Only the first limit files."""
    files = sorted(p for p in Path(root).rglob("*") if p.is_file())
    for path in files[:limit]:
        print(f"  {path.relative_to(root).as_posix():55} {path.stat().st_size / 1e3:8.1f} KB")
    if len(files) > limit:
        print(f"  ... {len(files) - limit} more")
    size = sum(p.stat().st_size for p in files)
    print(f"  files: {len(files)}, total " + (f"{size / 1e6:.1f} MB" if size >= 1e6 else f"{size / 1e3:.1f} KB"))

write_partitioned(con)
tree(BY_MONTH)
```

```text
  year=2026/month=10/status=cancelled/data_0.parquet         253.4 KB
  year=2026/month=10/status=delivered/data_0.parquet        3079.7 KB
  year=2026/month=10/status=returned/data_0.parquet          112.0 KB
  year=2026/month=9/status=cancelled/data_0.parquet          239.0 KB
  year=2026/month=9/status=delivered/data_0.parquet         2960.6 KB
  year=2026/month=9/status=returned/data_0.parquet           104.9 KB
  files: 6, total 6.7 MB
```

The files themselves have **no** columns `year`, `month`, `status`: their values are only in the folder names. `read_parquet(..., hive_partitioning = true)` brings them back as ordinary columns, and if a filter is about a partition key, the unneeded folders are dropped **before** reading. This is **partition pruning**:

```python
PRUNING_SQL = f"""
SELECT count(*) AS orders, round(sum(total), 2) AS revenue
FROM read_parquet('{BY_MONTH}/**/*.parquet', hive_partitioning = true)
WHERE year = 2026 AND month = 10 AND status = 'delivered'
"""

pruned_orders, pruned_revenue = con.sql(PRUNING_SQL).fetchall()[0]
print(f"delivered in October: {pruned_orders} orders for {pruned_revenue} UAH")
explain(con, PRUNING_SQL)
```

```text
delivered in October: 151349 orders for 51333143.99 UAH
…
┌─────────────┴─────────────┐
│        READ_PARQUET       │
│    ────────────────────   │
│         Function:         │
│        READ_PARQUET       │
│                           │
│     Projections: total    │
│                           │
│       File Filters:       │
│   (status = 'delivered')  │
│        (month = 10)       │
│                           │
│    Scanning Files: 1/6    │
│                           │
│        ~11,930 rows       │
└───────────────────────────┘
```

`File Filters` and `Scanning Files: 1/6`: one of six files was read. On a lake of several years this is the difference between seconds and hours.

!!! warning "Partition keys: Latin letters or numbers"
    The value of a key becomes a folder name. DuckDB encodes Cyrillic as `district=%D0%9F%D0%BE…`. You can read such a lake, but it is inconvenient for a person, and other tools may decode it differently. Partition by date, year, month, code or `id`.

### The small files problem

If you partition too finely, there are too many files: each has to be opened and its metadata read, and in cloud storage each one also needs a separate network request. Let us partition the same orders by **restaurant and day**: 36 × 61 = 2196 partitions of about 150 rows each.

```python
TINY = LAKE / "orders_tiny_files"


def write_tiny_files(con):
    con.sql(f"""
        COPY orders TO '{TINY}'
        (FORMAT PARQUET, PARTITION_BY (restaurant_id, order_date), OVERWRITE_OR_IGNORE)
    """)


def compare_small_files(con):
    tiny_sql = f"SELECT status, sum(total) FROM read_parquet('{TINY}/**/*.parquet', hive_partitioning = true) GROUP BY ALL"
    one_sql = f"SELECT status, sum(total) FROM read_parquet('{PARQUET_PATH}') GROUP BY ALL"
    return best_time(lambda: con.sql(tiny_sql).fetchall()), best_time(lambda: con.sql(one_sql).fetchall())

write_tiny_files(con)
partitions = sum(1 for p in TINY.glob("*/*") if p.is_dir())
tiny_files = list(TINY.rglob("*.parquet"))
print(f"partitions: {partitions}, files: {len(tiny_files)}, "
      f"total {sum(p.stat().st_size for p in tiny_files) / 1e6:.1f} MB against {PARQUET_PATH.stat().st_size / 1e6:.1f} MB of one file")
t_tiny, t_one = compare_small_files(con)
print(f"small files: {t_tiny:.3f} s | one file: {t_one:.4f} s | {t_tiny / t_one:.0f} times slower")
```

```text
partitions: 2196, files: 2215, total 10.5 MB against 6.8 MB of one file
small files: 0.139 s | one file: 0.0021 s | 65 times slower
```

There are slightly more files than partitions: DuckDB writes in several threads, and sometimes a partition gets two files (`data_0`, `data_1`). The same data takes more space (every file has its own schema and metadata) and is read dozens of times slower.

!!! tip "File size and partitioning"
    - A Parquet file: from tens to hundreds of megabytes; row groups: tens to hundreds of thousands of rows.
    - Partition by a key that people **really filter by** (date, month), and so that a partition holds at least megabytes.
    - If small files have piled up (a new file every 5 minutes), **compact** them from time to time: rewrite the partition into one file.

## Medallion architecture: bronze → silver → gold { #medallion }

[7. From bronze to silver and quarantine](https://nikoriak.dev/data-science-visualization/en/05_duckdb_07_cleaning/)

**Try it yourself.** Two of 12 rows are exact copies of others. One unique order lacks a status. Predict the silver and quarantine counts and account for all 12 rows.

The most common way to bring order to a lake is **three layers**, like medals:

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    A["app<br>CSV every day"] --> B
    T["taxi service<br>JSON every day"] --> B
    B[("BRONZE<br>raw files as they are<br>duplicates, junk")] -- "types, no duplicates,<br>rules" --> S[("SILVER<br>clean events, Parquet,<br>partitioned by day")]
    B -- "rejected rows<br>with a reason" --> Q[("QUARANTINE")]
    S -- "aggregates,<br>star schema" --> G[("GOLD<br>data marts for reports")]
    G --> D["dashboard,<br>the owner"]

    class A,T,D step
    class B warning
    class S decision
    class G success
    class Q error
```

| layer | what is there | who reads it | rule |
|---|---|---|---|
| **bronze** | a byte-for-byte copy of the source | the pipeline, error investigation | only append, never edit |
| **silver** | the same events, but clean: types, no duplicates, checked | analysts, data science | one event, one row |
| **gold** | aggregates and data marts for specific questions | dashboards, the owner | small, fast, understandable |

Bronze keeps everything, so any cleaning mistake can be fixed, and silver and gold **recalculated** from scratch.

| | **ETL** (extract → transform → load) | **ELT** (extract → load → transform) |
|---|---|---|
| when you clean | before loading into the warehouse | after: you first put in the raw data (bronze) |
| where the transformation is | a separate program | SQL inside the analytical engine |
| raw source | often lost | stays in bronze, can be recalculated |
| typical for | classic warehouses | lakes and lakehouses (our pipeline) |

### Bronze: raw logs

The notebook takes the real orders of a day and "spoils" them the way it happens in life: duplicates (the app sent twice), `"412,50"` with a comma, `n/a` instead of the amount, negative amounts, an empty or non-existent restaurant, ` Delivered` with a space and a capital letter. The set `BROKEN` remembers which `id` values are spoiled beyond repair, and we will compare the result with it. The beginning of the file for 1 September:

```text
order_id,ts,restaurant_id,driver_id,customer_id,items,total,status
4105,2026-09-01 20:28:30,36,6,37525,2,294.71,cancelled
3706,2026-09-01 19:22:29,34,46,39479,1,286.5,delivered
3818,2026-09-01 19:39:36,31,17,5550,6,392.55,delivered
2028,2026-09-01 14:36:39,16,20,32058,3,299.27,delivered
4559,2026-09-01 21:46:34,17,4,21353,2,222.41,delivered
```

Before cleaning, let us find out **what exactly** is broken: we read all CSV files as text (`all_varchar = true`), so that no row is lost because of a type error, and count the problems with `count(*) FILTER (WHERE …)`:

```python
PROFILE_SQL = f"""
SELECT count(*)                                                   AS rows,
       count(DISTINCT order_id)                                   AS unique_ids,
       count(*) FILTER (WHERE total LIKE '%,%')                   AS comma_total,
       count(*) FILTER (WHERE TRY_CAST(replace(total, ',', '.') AS DECIMAL(10, 2)) IS NULL) AS bad_total,
       count(*) FILTER (WHERE total LIKE '-%')                    AS negative,
       count(*) FILTER (WHERE restaurant_id IS NULL)              AS no_restaurant,
       count(*) FILTER (WHERE status NOT IN ('delivered', 'cancelled', 'returned')) AS odd_status
FROM read_csv('{BRONZE}/orders/*.csv', all_varchar = true)
"""
con.sql(PROFILE_SQL)
```

```text
┌────────┬────────────┬─────────────┬───────────┬──────────┬───────────────┬────────────┐
│  rows  │ unique_ids │ comma_total │ bad_total │ negative │ no_restaurant │ odd_status │
│ int64  │   int64    │    int64    │   int64   │  int64   │     int64     │   int64    │
├────────┼────────────┼─────────────┼───────────┼──────────┼───────────────┼────────────┤
│ 297568 │     291758 │        5942 │      1493 │      956 │          1455 │       8920 │
└────────┴────────────┴─────────────┴───────────┴──────────┴───────────────┴────────────┘
```

### The pipeline package

The code of the pipeline lives not in the notebook but in a **package** split by roles:

```text
duckdb_lab/
├── smachno_lake/
│   ├── __init__.py
│   ├── transform.py   ← pure functions: DataFrame → DataFrame (no files), easy to test
│   ├── pipeline.py    ← extract and load: reads bronze, writes silver and quarantine
│   └── quality.py     ← data quality checks
└── tests/
    └── test_transform.py
```

`transform.py` knows nothing about files: the input is a raw DataFrame, the output is a pair "clean, rejected". The SQL runs in its **own** DuckDB database in memory, so the function does not depend on outside state:

```python title="smachno_lake/transform.py"
"""Silver layer: pure transformations "raw DataFrame → (clean, rejected)".

No files, network or global state, so the functions are easy to test.
"""
import duckdb
import pandas as pd

VALID_STATUSES = ("delivered", "cancelled", "returned")

TYPED_ORDERS_SQL = """
SELECT
    TRY_CAST(order_id AS BIGINT)       AS order_id,
    TRY_CAST(ts AS TIMESTAMP)          AS ts,
    TRY_CAST(restaurant_id AS INTEGER) AS restaurant_id,
    TRY_CAST(driver_id AS INTEGER)     AS driver_id,
    TRY_CAST(customer_id AS INTEGER)   AS customer_id,
    TRY_CAST(items AS INTEGER)         AS items,
    TRY_CAST(replace(replace(trim(total), ' ', ''), ',', '.') AS DECIMAL(10, 2)) AS total,
    lower(trim(status))                AS status,
    total                              AS total_raw
FROM raw
QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY ts) = 1   -- duplicates: keep one record
"""

CHECKED_SQL = """
SELECT *,
    CASE
        WHEN order_id IS NULL OR ts IS NULL                         THEN 'bad_id_or_time'
        WHEN restaurant_id IS NULL                                  THEN 'no_restaurant'
        WHEN restaurant_id NOT IN (SELECT restaurant_id FROM known) THEN 'unknown_restaurant'
        WHEN total IS NULL                                          THEN 'bad_total'
        WHEN total <= 0                                             THEN 'non_positive_total'
        WHEN status IS NULL OR NOT list_contains(?, status)                           THEN 'bad_status'
    END AS reject_reason
FROM typed
"""


def clean_orders(raw: pd.DataFrame, known_restaurants) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Raw orders (everything as text) → (clean rows, rejected rows with a reason)."""
    con = duckdb.connect()                          # our own empty database in memory
    con.register("raw", raw)
    con.register("known", pd.DataFrame({"restaurant_id": list(known_restaurants)}))
    con.execute(f"CREATE TEMP TABLE typed AS {TYPED_ORDERS_SQL}")
    con.execute(f"CREATE TEMP TABLE checked AS {CHECKED_SQL}", [list(VALID_STATUSES)])
    good = con.sql("SELECT * EXCLUDE (total_raw, reject_reason) FROM checked "
                   "WHERE reject_reason IS NULL ORDER BY order_id").df()
    rejected = con.sql("SELECT order_id, restaurant_id, total_raw, status, reject_reason FROM checked "
                       "WHERE reject_reason IS NOT NULL ORDER BY order_id").df()
    con.close()
    return good, rejected
```

Two steps: `TYPED_ORDERS_SQL` turns text into types (`TRY_CAST`, without crashes) and removes duplicates with `QUALIFY row_number() … = 1`; `CHECKED_SQL` writes for every row the **first** reason for rejection, or `NULL`. One day:

```python
from smachno_lake.transform import clean_orders

KNOWN_RESTAURANTS = restaurants["restaurant_id"].tolist()
raw_day = con.sql(f"SELECT * FROM read_csv('{BRONZE}/orders/orders_2026-09-01.csv', all_varchar = true)").df()

good_day, rejected_day = clean_orders(raw_day, KNOWN_RESTAURANTS)
print(f"raw rows: {len(raw_day)}, clean: {len(good_day)}, rejected: {len(rejected_day)}")
print(rejected_day["reject_reason"].value_counts().to_string())
print(good_day.dtypes.to_string())
```

```text
raw rows: 5135, clean: 4955, rejected: 80
reject_reason
bad_total             29
no_restaurant         24
non_positive_total    18
unknown_restaurant     9
order_id                  int64
ts               datetime64[us]
restaurant_id             int32
driver_id                 int32
customer_id               int32
items                     int32
total                   float64
status                      str
```

From 5135 raw rows there are 5035 unique orders: 4955 clean ones and 80 in quarantine with a reason. `total` in pandas is `float64` (this is how DuckDB converts `DECIMAL` for pandas), so when writing to silver we will bring back `DECIMAL(10, 2)`.

### A test for the transformation

We check a pure function with a **small** DataFrame where every row is known:

```python title="tests/test_transform.py"
import pandas as pd

from smachno_lake.transform import clean_orders

RAW = pd.DataFrame({
    "order_id":      ["1", "1", "2", "3", "4", "5"],
    "ts":            ["2026-09-01 10:00:00"] * 6,
    "restaurant_id": ["7", "7", "7", None, "999", "7"],
    "driver_id":     ["3"] * 6,
    "customer_id":   ["100"] * 6,
    "items":         ["2"] * 6,
    "total":         ["412,50", "412,50", "n/a", "300", "250", "-10"],
    "status":        [" Delivered", " Delivered", "delivered", "delivered", "cancelled", "delivered"],
})
# …
def test_every_bad_row_has_reason():
    _, rejected = clean_orders(RAW, known_restaurants=[7])
    assert dict(zip(rejected["order_id"], rejected["reject_reason"])) == {
        2: "bad_total", 3: "no_restaurant", 4: "unknown_restaurant", 5: "non_positive_total"}


def test_nothing_lost():
    good, rejected = clean_orders(RAW, known_restaurants=[7])
    assert len(good) + len(rejected) == RAW["order_id"].nunique()
```

```text
$ python -m pytest -q tests
3 passed in 0.38s
```

The last test is the main invariant of any cleaning: **clean + rejected = unique raw**, no row disappeared silently.

### Idempotent loading

An idempotent load gives the same result on repeated runs with identical inputs. Here one process replaces one local file in each partition.

```python title="smachno_lake/pipeline.py"
"""Extract and load: everything that touches files. The cleaning logic is in transform.py."""
from datetime import date
from pathlib import Path

import duckdb
import pandas as pd

from .transform import clean_orders

SILVER_SELECT = """
SELECT order_id::BIGINT AS order_id, ts::TIMESTAMP AS ts, restaurant_id::INTEGER AS restaurant_id,
       driver_id::INTEGER AS driver_id, customer_id::INTEGER AS customer_id, items::INTEGER AS items,
       total::DECIMAL(10, 2) AS total, status::VARCHAR AS status
FROM data
"""
# …
def pending_days(lake: Path) -> list[date]:
    """Incremental load: the days that are in bronze but not yet in silver."""
    done = set(silver_days(lake))
    return [day for day in bronze_days(lake) if day not in done]
# …
def write_partition(data: pd.DataFrame, target: Path,
                    select_sql: str = "SELECT * FROM data"
                    ) -> Path:
    """Replace one file in a local partition."""
    target.mkdir(parents=True, exist_ok=True)
    tmp = target / "data.parquet.tmp"
    try:
        with duckdb.connect() as con:
            con.register("data", data)
            con.execute(f"COPY ({select_sql}) TO '{tmp}' "
                        "(FORMAT PARQUET)")
        tmp.replace(target / "data.parquet")
    finally:
        tmp.unlink(missing_ok=True)
    return target


def load_day(lake: Path, day: date, known_restaurants) -> dict:
    raw = extract_orders(lake, day)
    good, rejected = clean_orders(raw, known_restaurants)
    write_partition(good, lake / "silver" / "orders" / f"order_date={day}", SILVER_SELECT)
    write_partition(rejected, lake / "quarantine" / "orders" / f"order_date={day}")
    return {"day": day, "raw": len(raw), "silver": len(good), "rejected": len(rejected)}
```

“The distinct ID count is unchanged,” Solomiia said. “I nearly hit Send. But the amount doubled.”

Anna asked her to write one ID twice with the receipt amount beside each entry. Solomiia crossed out the second ID. Out of habit she still added the second amount to the first.

“Now I see it. I checked distinct IDs but added money from every row.”

[8. Loading the same day twice](https://nikoriak.dev/data-science-visualization/en/05_duckdb_08_reload/)

**Try it yourself.** Load one day of rides twice. Compare rows, distinct IDs and total fares. Then correct one fare and explain which check should change.

In the notebook `load_day_append` adds a new file, while `pipeline.load_day` replaces the day’s partition. Run this snippet after defining both functions in lesson 8.

Read the four numbers after each run number. They show rows, distinct orders, revenue from deliveries and an illustrative daily contribution. Smachno contributes 1% of delivered revenue. For this experiment we round it to two decimal places once for the day. The weekly report will calculate the contribution afresh from the entire week’s revenue.

The naive loader adds a file in a temporary directory. The regular pipeline replaces the September first partition. Predict which numbers will change in each pair of lines.

```python
from tempfile import TemporaryDirectory
from decimal import Decimal, ROUND_HALF_UP

def donation(revenue):
    return (revenue / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def day_report(lake, day, layer="silver"):
    files = lake / layer / "orders" / f"order_date={day}" / "*.parquet"
    with duckdb.connect() as db:
        return db.execute("""
            SELECT count(*), count(DISTINCT order_id),
                   coalesce(sum(total) FILTER (WHERE status = 'delivered'), 0)
            FROM read_parquet(?)
        """, [str(files)]).fetchone()

day = date(2026, 9, 1)
with TemporaryDirectory() as folder:
    trial = Path(folder)
    source = trial / "bronze" / "orders" / f"orders_{day}.csv"
    source.parent.mkdir(parents=True)
    shutil.copyfile(BRONZE / "orders" / source.name, source)
    for run in (1, 2):
        load_day_append(trial, day, KNOWN_RESTAURANTS)
        appended = day_report(trial, day, "silver_append")
        print("append", run, *appended, donation(appended[2]))

for run in (1, 2):
    pipeline.load_day(LAKE, day, KNOWN_RESTAURANTS)
    result = day_report(LAKE, day)
    print("replace", run, *result, donation(result[2]))
    if run == 1:
        baseline = result
    assert result == baseline

rows, ids, revenue = baseline
assert rows == ids == len(good_day)
assert appended == (2 * rows, ids, 2 * revenue)
```

```text
append 1 4955 4955 1523423.89 15234.24
append 2 9910 4955 3046847.78 30468.48
replace 1 4955 4955 1523423.89 15234.24
replace 2 4955 4955 1523423.89 15234.24
```

The previous file stays in place while the temporary file is written. Silver and quarantine are replaced separately. If a failure occurs between them, reload the entire day.

### Incremental loading

Explicitly rerun `load_day` for a corrected file from a day already processed. `pending_days` compares the days in bronze and in silver, and `run_pending` loads only the missing ones. The first run skips 1 September (it is already there):

```python
start = time.perf_counter()
report = pd.DataFrame(pipeline.run_pending(LAKE, KNOWN_RESTAURANTS))
print(f"days loaded: {len(report)} in {time.perf_counter() - start:.1f} s; the first is {report['day'].iloc[0]}")
print(report[["raw", "silver", "rejected"]].sum().to_string())
print("days in silver:", len(pipeline.silver_days(LAKE)))
```

```text
days loaded: 53 in 5.4 s; the first is 2026-09-02
raw         292433
silver      282430
rejected      4293
days in silver: 54
```

A week passed, and files for 25–31 October appeared in bronze:

```python
for day in LAST_WEEK:
    write_bronze_day(day, bronze_rng)
print("waiting to be processed:", [str(d) for d in pipeline.pending_days(LAKE)])

new = pipeline.run_pending(LAKE, KNOWN_RESTAURANTS)
print("days processed:", len(new), "| now in silver:", len(pipeline.silver_days(LAKE)))
print("second run:", pipeline.run_pending(LAKE, KNOWN_RESTAURANTS), "— nothing new")
```

```text
waiting to be processed: ['2026-10-25', '2026-10-26', '2026-10-27', '2026-10-28', '2026-10-29', '2026-10-30', '2026-10-31']
days processed: 7 | now in silver: 61
second run: [] — nothing new
```

“The list of new days is empty,” Solomiia said. “But Ihor just sent a corrected log for September first. Order 1 was returned.”

“What exactly does `pending_days` compare?”

“Dates. September first is already there. I could run `run_pending` all afternoon and get the same stale amount every time!”

“Which day will you ask it to rebuild?”

“September first. I’ll check that Ihor sent the whole day first. If I replace it with a single return, I’ll wipe out the rest of the day.”

Keep versions `v1` and `v2` in a temporary directory. In the second version we change the status on every copy of the order. The active file holds one complete version at a time. Predict what will change after `load_day`. Should the returned order disappear from silver?

```python
day = date(2026, 9, 1)
with TemporaryDirectory() as folder:
    trial = Path(folder)
    source = trial / "bronze" / "orders" / f"orders_{day}.csv"
    source.parent.mkdir(parents=True)
    v1, v2 = trial / "v1.csv", trial / "v2.csv"
    shutil.copyfile(BRONZE / "orders" / source.name, v1)
    shutil.copyfile(v1, source)
    pipeline.run_pending(trial, KNOWN_RESTAURANTS)
    assert day_report(trial, day) == baseline

    receipt = good_day.loc[good_day["status"].eq("delivered")].iloc[0]
    amount = Decimal(str(receipt["total"]))
    revised = pipeline.extract_orders(trial, day)
    match = revised["order_id"].eq(str(receipt["order_id"]))
    assert match.any()
    revised.loc[match, "status"] = "returned"
    revised.to_csv(v2, index=False)
    shutil.copyfile(v2, source)
    assert pipeline.run_pending(trial, KNOWN_RESTAURANTS) == []
    assert day_report(trial, day) == baseline
    print("v1", receipt["order_id"], amount, donation(baseline[2]))

    for run in (1, 2):
        stats = pipeline.load_day(trial, day, KNOWN_RESTAURANTS)
        updated = day_report(trial, day)
        assert updated == (baseline[0], baseline[1], baseline[2] - amount)
        assert stats["rejected"] == len(rejected_day)
        print("v2", run, *updated, donation(updated[2]))
```

```text
v1 1 243.34 15234.24
v2 1 4955 4955 1523180.55 15231.81
v2 2 4955 4955 1523180.55 15231.81
```

“Same ID, different status. The 243.34 UAH return reduced revenue, but the silver row count stayed the same. Both runs give a daily contribution of 15,231.81 UAH. A return is a real event. It doesn’t belong in quarantine.”

“What will Marta see now?”

“If I update only silver, her old report will still show the old total. I have to rebuild the affected daily and weekly gold summaries, check the difference and tell Marta which version to use.”

We tested the daily contribution on a temporary copy. The main lake retains the original data for the marts we’ll build below.

### Quality checks as code

A quality check is a function that counts violations of a rule and returns a description of the problem or `None`. The set of checks runs after every load: it is better to fail with a message than to silently show the owner a wrong revenue. This is how `dbt tests`, Great Expectations and Soda work. Here is the simplest version:

```python title="smachno_lake/quality.py"
"""Data quality checks. Each returns None (all is well) or a text describing the problem.

Table and column names are put in with an f-string: only from the pipeline code, never from a user.
"""


def check_not_null(con, table, column):
    bad = con.sql(f"SELECT count(*) FROM {table} WHERE {column} IS NULL").fetchall()[0][0]
    return f"{table}.{column}: {bad} empty" if bad else None


def check_unique(con, table, column):
    bad = con.sql(f"SELECT count({column}) - count(DISTINCT {column}) FROM {table}").fetchall()[0][0]
    return f"{table}.{column}: {bad} duplicates" if bad else None
# …
def run_checks(con, checks):
    """checks is a list of tuples (function, arguments…). Returns a list of problems: empty means the data is fine."""
    return [problem for check, *args in checks if (problem := check(con, *args))]
```

```python
from smachno_lake.quality import (check_accepted, check_foreign_key, check_not_null, check_range,
                                  check_unique, run_checks)

SILVER_ORDERS = LAKE / "silver" / "orders"
SILVER_VIEW = f"CREATE OR REPLACE VIEW silver_orders AS SELECT * FROM read_parquet('{SILVER_ORDERS}/*/*.parquet', hive_partitioning = true)"
BRONZE_VIEW = f"CREATE OR REPLACE VIEW bronze_orders AS SELECT * FROM read_csv('{BRONZE}/orders/*.csv', all_varchar = true)"

def order_checks(table):
    """The same rules for any table of orders, raw or clean."""
    return [
        (check_not_null, table, "order_id"),
        (check_unique, table, "order_id"),
        (check_not_null, table, "restaurant_id"),
        (check_accepted, table, "status", ["delivered", "cancelled", "returned"]),
    ]


SILVER_ONLY = [
    (check_range, "silver_orders", "total", 0.01, 50_000),
    (check_foreign_key, "silver_orders", "restaurant_id", "restaurants", "restaurant_id"),
]

con.sql(SILVER_VIEW)
con.sql(BRONZE_VIEW)
print("silver:", run_checks(con, order_checks("silver_orders") + SILVER_ONLY) or "all checks passed ✅")
print("bronze:")
for problem in run_checks(con, order_checks("bronze_orders")):
    print("  ⚠️", problem)
```

```text
silver: all checks passed ✅
bronze:
  ⚠️ bronze_orders.order_id: 6571 duplicates
  ⚠️ bronze_orders.restaurant_id: 1665 empty
  ⚠️ bronze_orders.status: 10027 values not allowed
```

The same rules find three problems in bronze and none in silver. The generator knows the "truth", so we check it too: silver must contain all orders except the ones spoiled beyond repair, with the same amounts.

```text
silver: 324935 orders, quarantine: 4959, spoiled: 4959
silver sum = original sum: 110 215 587.22 UAH
```

## Gold and the star schema { #star }

[9. Star schema and gold data marts](https://nikoriak.dev/data-science-visualization/en/05_duckdb_09_star/)

**Try it yourself.** Taras wants to hand out cards each week. Which fields distinguish couriers, districts and weeks? Test with two couriers who share a name.

Silver holds clean **events**. For the owner's questions ("revenue by cuisine at weekends", "best courier of the month") the data is organized into a **star schema** (Ralph Kimball's methodology):

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_ORDERS : "when"
    DIM_RESTAURANT ||--o{ FACT_ORDERS : "where"
    DIM_DRIVER ||--o{ FACT_ORDERS : "who delivered"
    FACT_ORDERS {
        bigint order_id
        date date_key FK
        int restaurant_id FK
        int driver_id FK
        int items
        decimal total
        varchar status
    }
    DIM_DATE {
        date date_key PK
        int year
        int month
        varchar weekday
        boolean is_weekend
    }
    DIM_RESTAURANT {
        int restaurant_id PK
        varchar name
        varchar cuisine
        varchar district
    }
    DIM_DRIVER {
        int driver_id PK
        varchar name
        varchar home_district
        varchar vehicle
    }
```

- **the fact table** (`fact_`): events with numbers that you sum up, such as quantity and amount. Long and narrow;
- **dimension tables** (`dim_`): "who, where, when", descriptions that you group and filter by. Short and wide.

A question to a star always has the same shape: facts `JOIN` the needed dimensions → `WHERE` → `GROUP BY` dimension attributes → aggregates of facts. Unlike the normalized schema of an OLTP database, here the dimensions are deliberately "flat" (the district is right in `dim_restaurant`), so that a report needs as few joins as possible.

### The warehouse: dimensions as tables, facts as a view over the lake

```python
WAREHOUSE = LAB / "warehouse.duckdb"
STAR_SQL = [
    "CREATE OR REPLACE TABLE dim_restaurant AS SELECT restaurant_id, name, cuisine, district FROM restaurants",
    "CREATE OR REPLACE TABLE dim_driver AS SELECT driver_id, name, district AS home_district, vehicle FROM drivers",
    """CREATE OR REPLACE TABLE dim_date AS
       SELECT d::DATE AS date_key, year(d) AS year, month(d) AS month, isodow(d) AS weekday_num,
              ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'][isodow(d)] AS weekday, isodow(d) >= 6 AS is_weekend
       FROM range(DATE '2026-09-01', DATE '2026-11-01', INTERVAL 1 DAY) AS t(d)""",
    f"""CREATE OR REPLACE VIEW fact_orders AS
        SELECT order_id, order_date AS date_key, restaurant_id, driver_id, customer_id, items, total, status
        FROM read_parquet('{SILVER_ORDERS}/*/*.parquet', hive_partitioning = true)""",
]


def build_warehouse(path):
    wh = duckdb.connect(str(path))
    for statement in STAR_SQL:
        wh.sql(statement)
    return wh

wh = build_warehouse(WAREHOUSE)
wh.sql("SELECT table_name, table_type FROM information_schema.tables ORDER BY table_name")
```

```text
┌────────────────┬────────────┐
│   table_name   │ table_type │
│    varchar     │  varchar   │
├────────────────┼────────────┤
│ dim_date       │ BASE TABLE │
│ dim_driver     │ BASE TABLE │
│ dim_restaurant │ BASE TABLE │
│ fact_orders    │ VIEW       │
└────────────────┴────────────┘
```

`fact_orders` is a **view** over the Parquet files of silver: the data is not copied, the warehouse reads the lake. `dim_date` is generated by the SQL function `range` day by day. A date dimension is a handy place to keep everything you group by: day of the week, weekend flag, month.

```python
WEEKDAY_SQL = """
SELECT d.weekday_num, d.weekday,
       round(count(*) / count(DISTINCT f.date_key))::INTEGER AS orders_per_day,
       round(avg(f.total), 2)                        AS avg_check
FROM fact_orders AS f
JOIN dim_date AS d USING (date_key)
WHERE f.status = 'delivered'
GROUP BY ALL
ORDER BY d.weekday_num
"""
wh.sql(WEEKDAY_SQL)
```

```text
┌─────────────┬─────────┬────────────────┬───────────┐
│ weekday_num │ weekday │ orders_per_day │ avg_check │
│    int64    │ varchar │     int32      │  double   │
├─────────────┼─────────┼────────────────┼───────────┤
│           1 │ Mon     │           4383 │    337.24 │
│           2 │ Tue     │           4434 │    339.06 │
│           3 │ Wed     │           4435 │    338.81 │
│           4 │ Thu     │           4420 │    340.36 │
│           5 │ Fri     │           4419 │    339.46 │
│           6 │ Sat     │           5763 │    339.31 │
│           7 │ Sun     │           5748 │    338.89 │
└─────────────┴─────────┴────────────────┴───────────┘
```

On Saturday and Sunday there are a third more orders, while the average check is the same, exactly as built into the generator.

### Data marts and idempotent publication

A **data mart** is a ready small table for a specific report: a dashboard reads it instantly, without scanning hundreds of thousands of facts.

```python
GOLD = LAKE / "gold"
MARTS = {
    "daily_district": """
        SELECT f.date_key, r.district, count(*) AS orders, round(sum(f.total), 2) AS revenue,
               round(avg(f.total), 2) AS avg_check
        FROM fact_orders AS f JOIN dim_restaurant AS r USING (restaurant_id)
        WHERE f.status = 'delivered'
        GROUP BY ALL ORDER BY ALL""",
    "driver_monthly": """
        SELECT d.year, d.month, dr.name AS driver, dr.vehicle, count(*) AS orders, round(sum(f.total), 2) AS revenue
        FROM fact_orders AS f JOIN dim_driver AS dr USING (driver_id) JOIN dim_date AS d USING (date_key)
        WHERE f.status = 'delivered'
        GROUP BY ALL ORDER BY ALL""",
}


def publish_marts(wh):
    GOLD.mkdir(exist_ok=True)
    for name, sql in MARTS.items():
        wh.sql(f"COPY ({sql}) TO '{GOLD / f'{name}.parquet'}' (FORMAT PARQUET)")

publish_marts(wh)
tree(GOLD)
print(wh.sql(f"""
    SELECT district, round(sum(revenue) / 1e6, 2) AS revenue_mln, sum(orders)::BIGINT AS orders
    FROM '{GOLD / "daily_district.parquet"}'
    GROUP BY ALL ORDER BY revenue_mln DESC
"""))
```

```text
  daily_district.parquet                                       7.1 KB
  driver_monthly.parquet                                       2.9 KB
  files: 2, total 10.0 KB
┌────────────┬─────────────┬────────┐
│  district  │ revenue_mln │ orders │
│  varchar   │   double    │ int64  │
├────────────┼─────────────┼────────┤
│ Pechersk   │       28.32 │  95519 │
│ Podil      │       17.24 │  47666 │
│ Holosiiv   │       16.83 │  48737 │
│ Obolon     │       14.82 │  37039 │
│ Darnytsia  │        13.3 │  40466 │
│ Sviatoshyn │        8.59 │  22847 │
└────────────┴─────────────┴────────┘
```

The data mart `daily_district` has 366 rows instead of 330 thousand and takes 7 KB. (The numbers are smaller than in the report of the OLTP/OLAP section: silver does not have the 4959 spoiled orders.)

If a data mart lives as a **table** in a database, a transaction gives idempotency: delete the rows of the day and insert the new ones, together or not at all.

```python
MART_TABLE = """
CREATE TABLE IF NOT EXISTS mart_daily_district (
    date_key DATE, district VARCHAR, orders BIGINT, revenue DECIMAL(14, 2), avg_check DECIMAL(10, 2),
    PRIMARY KEY (date_key, district)
)
"""
INSERT_DAY = """
INSERT INTO mart_daily_district
SELECT f.date_key, r.district, count(*), sum(f.total), avg(f.total)
FROM fact_orders AS f JOIN dim_restaurant AS r USING (restaurant_id)
WHERE f.status = 'delivered' AND f.date_key = ?
GROUP BY ALL
"""


def publish_day(wh, day):
    """Recalculate the data mart for one day: DELETE + INSERT atomically."""
    wh.execute("BEGIN TRANSACTION")
    try:
        wh.execute("DELETE FROM mart_daily_district WHERE date_key = ?", [day])
        wh.execute(INSERT_DAY, [day])
        wh.execute("COMMIT")
    except Exception:
        wh.execute("ROLLBACK")
        raise
    return wh.execute("SELECT count(*) FROM mart_daily_district").fetchall()[0][0]

wh.sql(MART_TABLE)
for run in (1, 2):
    print(f"run {run}: rows in the data mart — {publish_day(wh, date(2026, 10, 3))}")
for day in ALL_DAYS:
    publish_day(wh, day)
print("after all 61 days:", wh.sql("SELECT count(*) FROM mart_daily_district").fetchall()[0][0])
```

```text
run 1: rows in the data mart — 6
run 2: rows in the data mart — 6
after all 61 days: 366
```

Without `DELETE`, the second run would fail on `PRIMARY KEY (date_key, district)`. The primary key of the data mart also protects against doubling.

| way to be idempotent | where | how |
|---|---|---|
| overwrite a partition | lake files | a new file in `.tmp`, then replace the partition folder |
| DELETE + INSERT in a transaction | a database table | `BEGIN` → `DELETE … WHERE day = ?` → `INSERT …` → `COMMIT` |
| `INSERT … ON CONFLICT DO UPDATE` (upsert) | a table with a primary key | a row with the same key is updated, not duplicated |
| `MERGE INTO` | table formats (Iceberg, Delta, DuckLake) | insert new, update existing, in one command |

### The data catalog

When there are dozens of datasets, you need an answer to "what is here, where does it come from, what is the schema, when was it updated?". This is a **metadata catalog**. The simplest one is a file `catalog.json` that the pipeline updates after every run; large systems (AWS Glue Data Catalog, Unity Catalog, Iceberg catalogs) do the same at company scale.

```python
DATASETS = [
    ("orders", "bronze", f"{BRONZE}/orders/*.csv", "csv", "—"),
    ("orders", "silver", f"{SILVER_ORDERS}/*/*.parquet", "parquet", "order_date"),
    ("orders_rejected", "quarantine", f"{LAKE}/quarantine/orders/*/*.parquet", "parquet", "order_date"),
    ("daily_district", "gold", f"{GOLD}/daily_district.parquet", "parquet", "—"),
    ("driver_monthly", "gold", f"{GOLD}/driver_monthly.parquet", "parquet", "—"),
]


def describe_dataset(con, name, layer, pattern, fmt, partition):
    reader = "read_csv(?, all_varchar = true)" if fmt == "csv" else "read_parquet(?, hive_partitioning = true)"
    relation = con.sql(f"SELECT * FROM {reader}", params=[pattern])
    files = sorted(Path().glob(pattern))
    return {
        "dataset": name, "layer": layer, "path": pattern, "format": fmt, "partitioned_by": partition,
        "files": len(files), "rows": con.execute(f"SELECT count(*) FROM {reader}", [pattern]).fetchall()[0][0],
        "size_mb": round(sum(f.stat().st_size for f in files) / 1e6, 2),
        "columns": dict(zip(relation.columns, map(str, relation.types))),
        "updated_at": time.strftime("%Y-%m-%d %H:%M", time.localtime(max(f.stat().st_mtime for f in files))),
    }


def build_catalog(con, path):
    catalog = [describe_dataset(con, *dataset) for dataset in DATASETS]
    path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    return catalog

catalog = build_catalog(con, LAKE / "catalog.json")
print(pd.DataFrame(catalog).drop(columns=["path", "columns", "updated_at"]).to_string(index=False))
print("schema of silver.orders:", catalog[1]["columns"])
```

```text
        dataset      layer  format partitioned_by  files   rows  size_mb
         orders     bronze     csv              —     61 336465    19.16
         orders     silver parquet     order_date     61 324935     6.75
orders_rejected quarantine parquet     order_date     61   4959     0.13
 daily_district       gold parquet              —      1    366     0.01
 driver_monthly       gold parquet              —      1    120     0.00
schema of silver.orders: {'order_id': 'BIGINT', 'ts': 'TIMESTAMP', 'restaurant_id': 'INTEGER', 'driver_id': 'INTEGER', 'customer_id': 'INTEGER', 'items': 'INTEGER', 'total': 'DECIMAL(10,2)', 'status': 'VARCHAR', 'order_date': 'DATE'}
```

The catalog shows the path of the data: bronze is 61 CSV files with duplicates (336 465 rows), silver is 61 Parquet partitions with types, then quarantine and two small data marts. The path to the files is passed here as a `?` parameter: `read_csv` and `read_parquet` accept it just like a value.

## Architecture: what lives where { #architecture }

While Solomiia was outside, Anna received a voice note from the front. Maksym sleepily wished her good morning. It was half past five in the evening.

Anna put in her earphones. At the start of the recording Maksym had laughed softly because he couldn’t get the word “morning” out on the first try. She played the laugh again.

> **Anna**
> I’d forgotten how you yawn right in my ear. Good morning, love.


```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    APP["customer<br>app"] --> API["FastAPI<br>backend"]
    API -- "current orders<br>INSERT / UPDATE" --> PG[("PostgreSQL<br>OLTP")]
    API -- "cache, counters,<br>queues" --> RD[("Redis")]
    PG -- "nightly<br>export" --> BR
    APP -- "event logs" --> BR
    subgraph LAKE["data lake: Parquet files"]
        BR[("bronze")] --> SV[("silver")] --> GD[("gold")]
    end
    SV --> DK["DuckDB<br>reports, analytics"]
    GD --> DK
    DK --> DASH["pandas, charts,<br>Dash"]

    class APP,API,DASH step
    class PG,RD decision
    class BR warning
    class SV,GD success
    class DK success
```

| question | tool |
|---|---|
| "create an order, take the money, do not lose it" | PostgreSQL |
| "how many orders in the last minute", "cache the report for 60 s" | Redis |
| "revenue by district over a year", "top couriers" | DuckDB over gold / silver |
| "keep everything as it is, we will sort it out later" | the bronze layer of the lake |

The structure of the pipeline repeats the layers: pure logic (`transform.py`) is separate from files (`pipeline.py`) and from quality rules (`quality.py`). Orchestration, who runs `run_pending` and when, is separate too: cron, GitHub Actions on a schedule, Airflow or Dagster.

### When DuckDB is not a good fit

DuckDB is a library **inside one process**. Only one process can open a `.duckdb` file for writing. A check: while the notebook holds `warehouse.duckdb`, a separate Python process tries to write into it, and then, when the file is closed, only to read it:

```python
WRITER = f"""
import duckdb
duckdb.connect({str(WAREHOUSE)!r}).sql("INSERT INTO dim_date SELECT * FROM dim_date LIMIT 1")
"""
READER = f"""
import duckdb
print(duckdb.connect({str(WAREHOUSE)!r}, read_only=True).sql("SELECT count(*) FROM dim_date").fetchall()[0][0])
"""

print("while wh is open, a second process writes:   ", run_python(WRITER))
wh.close()
print("wh is closed, a second process only reads:   ", run_python(READER))
```

`run_python(code)` (defined in the notebook) runs code in a separate process with `subprocess.run` and returns the exit code and a short message.

```text
while wh is open, a second process writes:    (1, 'IOException: Could not set lock on file')
wh is closed, a second process only reads:    (0, '61')
```

| ✅ DuckDB is a good fit | ❌ DuckDB is not a good fit |
|---|---|
| analytics in a notebook, script, pipeline | a web service backend that hundreds of users write to at once |
| reports over Parquet / CSV, a data lake | small "create an order" transactions |
| one process writes, many read ready files (`read_only=True`) | several servers write into one database |
| data up to hundreds of gigabytes on one machine | petabytes on a cluster (Spark, Trino, BigQuery) |

### Table formats and object storage

A folder with Parquet files has no transactions: if two pipelines overwrite a partition at the same time, someone will see half of it. Changing the schema or "rolling back" yesterday's load is manual work. **Table formats** solve these problems. They are a layer of metadata on top of the same Parquet files:

| format | where the metadata is | what it gives |
|---|---|---|
| [Apache Iceberg](https://iceberg.apache.org/docs/latest/) | metadata and manifest files next to the data + a catalog | transactions, snapshots and "time travel", changing schema and partitioning without rewriting |
| [Delta Lake](https://docs.delta.io/latest/index.html) | a transaction log `_delta_log/` in the table folder | transactions, version history, `MERGE`, `OPTIMIZE` (compaction) |
| [DuckLake](https://ducklake.select/) | an ordinary SQL database (PostgreSQL, SQLite, DuckDB) | the same, but the metadata is SQL tables; the DuckDB extension `ducklake` |

**Object storage** (Amazon S3, Google Cloud Storage, Azure Blob, Cloudflare R2, MinIO) is where such lakes usually live: cheap, unlimited in size, accessed over HTTP. For DuckDB the path changes, but the code does not (the `httpfs` extension; a network and access keys are needed; we do not run it in the notebook):

```sql
-- conceptually: the same lake in S3
INSTALL httpfs;
LOAD httpfs;
CREATE SECRET (TYPE s3, KEY_ID '...', SECRET '...', REGION 'eu-central-1');
SELECT order_date, sum(total)
FROM read_parquet('s3://smachno-lake/silver/orders/*/*.parquet', hive_partitioning = true)
WHERE order_date >= DATE '2026-10-01'
GROUP BY ALL;
```

## Practice { #practice }

[10. Monday at 8:47](https://nikoriak.dev/data-science-visualization/en/05_duckdb_10_report/)

**Try it yourself.** Two drivers each have three shifts. Replace one pair with a copy of another. Find the missing and repeated pairs even though there are still six records.

Lessons 3, 8 and 9 have three tasks with automatic checks: **the top 3 couriers of every district** with `QUALIFY` and a `?` parameter (after the section on window functions); **silver for taxi rides**, a function `clean_rides` with deduplication, types and quarantine, checked against the generator's "truth" and quality checks; **idempotent loading of one day of rides** into the Hive partition `ride_date=<day>/`. Below are four more exercises on the star schema and the pipeline.

### A worked example: the best weekend courier for each vehicle

"Which courier earned the most for us **at weekends**, separately among cars, scooters and bicycles?" A query to the warehouse `warehouse.duckdb`:

```python
WEEKEND_TOP_SQL = """
SELECT dr.vehicle, dr.name AS driver, count(*) AS orders, round(sum(f.total), 2) AS revenue,
       rank() OVER (PARTITION BY dr.vehicle ORDER BY sum(f.total) DESC) AS place
FROM fact_orders AS f
JOIN dim_driver AS dr USING (driver_id)
JOIN dim_date AS d USING (date_key)
WHERE f.status = 'delivered' AND d.is_weekend
GROUP BY dr.vehicle, dr.name
QUALIFY place = 1
ORDER BY revenue DESC
"""
wh = duckdb.connect("duckdb_lab/warehouse.duckdb")
print(wh.sql(WEEKEND_TOP_SQL))
```

```text
┌─────────┬───────────┬────────┬───────────────┬───────┐
│ vehicle │  driver   │ orders │    revenue    │ place │
│ varchar │  varchar  │ int64  │ decimal(38,2) │ int64 │
├─────────┼───────────┼────────┼───────────────┼───────┤
│ car     │ Serhii K. │   1699 │     597826.34 │     1 │
│ bicycle │ Ihor K.   │   1691 │     577186.76 │     1 │
│ scooter │ Halyna K. │   1674 │     570742.08 │     1 │
└─────────┴───────────┴────────┴───────────────┴───────┘
```

The order of thinking follows the shape of a star query:

1. **facts**: `fact_orders`, only delivered ones;
2. **dimensions**: `dim_driver` (vehicle, name) and `dim_date` (`is_weekend`). The weekend filter lives in the dimension, not in date arithmetic;
3. **groups**: the pair "vehicle, courier"; `GROUP BY` is listed explicitly, because `QUALIFY` does not work with `GROUP BY ALL`;
4. **window**: `rank()` inside each vehicle by revenue;
5. **window filter**: `QUALIFY place = 1`.

### Change the example: the best courier of the month

Rework the query: instead of weekends, take **every month** (`d.month`), keep **two** best couriers per vehicle in every month, and pass the number of places as a `?` parameter.

**Check criteria:**

- 12 rows: 2 months × 3 vehicle types × 2 places;
- `PARTITION BY` has both `d.month` and `dr.vehicle`;
- `QUALIFY place <= ?`, the value as a list in `wh.execute(sql, [2])`.

??? tip "Hint"
    `GROUP BY d.month, dr.vehicle, dr.name`, `rank() OVER (PARTITION BY d.month, dr.vehicle ORDER BY sum(f.total) DESC)`. Sorting: `ORDER BY d.month, dr.vehicle, place`.

### Try it yourself: a taxi data mart

After task 3, silver has rides for two days. Extend the pipeline:

- load all 61 days with `load_rides_day` (a second call must change nothing);
- build the gold data mart `gold/taxi_daily.parquet`: day, pickup district (`from_district`), number of rides, revenue, average distance;
- add quality checks from `quality.py`: `ride_id` is unique, `fare` is between 50 and 2000, `driver_id` is present in `drivers`.

**Check criteria:**

- the data mart has 61 × 6 = 366 rows;
- the sum of `fare` in the data mart equals the sum of `fare` for these days in the DataFrame `rides`;
- `run_checks` returns an empty list; a second run of `load_rides_day` changes no number.

### Find the bug { #find-bug }

A colleague decided that our whole silver layer is an unnecessary complication and wrote the cleaning as one query:

```python
BUGGY_SQL = """
SELECT DISTINCT order_id, TRY_CAST(total AS DECIMAL(10, 2)) AS total, status
FROM read_csv('duckdb_lab/lake/bronze/orders/*.csv', all_varchar = true)
WHERE TRY_CAST(total AS DECIMAL(10, 2)) > 0
"""
print(wh.sql(f"SELECT count(*) AS rows, count(*) FILTER (WHERE status <> lower(trim(status))) AS odd_status FROM ({BUGGY_SQL})"))
print(wh.sql("SELECT count(*) AS silver_rows FROM fact_orders"))
```

```text
┌────────┬────────────┐
│  rows  │ odd_status │
│ int64  │   int64    │
├────────┼────────────┤
│ 320661 │       9564 │
└────────┴────────────┘

┌─────────────┐
│ silver_rows │
│    int64    │
├─────────────┤
│      324935 │
└─────────────┘
```

The query ran without a single error. What is wrong with it?

??? success "Answer"
    Three problems. **First:** `TRY_CAST('412,50' AS DECIMAL)` gives `NULL`, and `NULL > 0` is not `true`, so `WHERE` silently threw away the orders with a comma, which could have been fixed (`replace(total, ',', '.')`): 320 661 rows against 324 935 in silver, so 4 274 real orders disappeared from the revenue. **Second:** the status is not normalized: 9 564 rows with ` Delivered` will not get into any report with `status = 'delivered'`. **Third:** the rejected rows left no trace, neither a reason nor a quarantine, and you can notice the loss only by reconciliation. That is why the silver layer is not an "extra step" but the place where every row is either fixed or set aside with a reason, and where a test checks the invariant "clean + rejected = unique raw". (`DISTINCT` worked here because our duplicates are exact copies; if the copies differed by a space in the status, it would not help either.)

## Summary

| concept | what to remember |
|---|---|
| OLTP / OLAP | process a transaction / analyse outcomes across transactions |
| row / column storage | read a whole record / only the needed columns, compress, process in vectors |
| DuckDB | an embedded analytical database: `duckdb.sql`, `duckdb.connect('file.duckdb')`, a DataFrame by name |
| result | `.df()`, `.fetchall()`, `.to_arrow_table()` |
| parameters | `?` and a list of values; table names only from your own code |
| friendly SQL | `GROUP BY ALL`, `EXCLUDE`, `REPLACE`, `SUMMARIZE`, `PIVOT`; the plan is `EXPLAIN ANALYZE` |
| window functions, `QUALIFY` | calculate over a group without collapsing rows; filter after windows |
| Parquet | columnar, typed, compressed; row groups with min / max; projection and predicate pushdown |
| data lake / warehouse / lakehouse | any files, schema-on-read / tables with a schema / tables on top of files |
| Hive partitioning | `key=value/` in the path; partition pruning; not finer than megabytes |
| medallion architecture | bronze (as is) → silver (clean) → gold (data marts); quarantine for the rejected |
| ETL / ELT | clean before loading / load raw data and clean it in the engine |
| idempotency | overwrite a partition or DELETE + INSERT in a transaction; a repeat does not duplicate |
| incremental loading | process only new days: bronze minus silver |
| star schema | facts (events, numbers) + dimensions (who, where, when) |
| quality, catalog | checks as code after every load; a description of the datasets |
| table formats | Iceberg, Delta Lake, DuckLake: transactions and versions on top of Parquet |

### Check yourself

1. Why is the same `GROUP BY` dozens of times faster in DuckDB than in SQLite, while for 2000 inserts it is the other way round?
2. Where does DuckDB get the table `orders` in `duckdb.sql("SELECT … FROM orders")` if we did not create it?
3. How does `QUALIFY` differ from `WHERE` and `HAVING`?
4. Why is Parquet smaller than CSV and faster to read? What are projection pushdown and predicate pushdown?
5. What is schema-on-read? Why do we read bronze as text?
6. What is Hive partitioning for, and why is partitioning "by restaurant and day" harmful?
7. What makes a load idempotent? Name two ways.
8. Why are rejected rows put into quarantine and not deleted?
9. How does a fact table differ from a dimension table?
10. When is DuckDB a bad choice, and what do you take instead?

??? success "Answers"

    1. Grouping benefits from column selection and batch processing. For inserts, call overhead and commit frequency matter.
    2. DuckDB works in the Python process and looks for `orders` among the variables: it is a pandas DataFrame (replacement scan). The same goes for Arrow tables. PostgreSQL is a separate server and sees only its own tables.
    3. `WHERE` filters rows before grouping, `HAVING` filters groups after `GROUP BY`, `QUALIFY` filters rows after window functions.
    4. The values of one column compress well (dictionary, differences), and the types are already stored, so nothing has to be parsed. Projection pushdown means reading only the needed columns; predicate pushdown means filtering while reading and skipping row groups by their min / max.
    5. The schema is applied by the reader, not by the writer. We read as text so that no row is lost because of a type error: we convert ourselves with `TRY_CAST` and see what exactly is broken.
    6. So that a query with a filter on the key reads only the needed folders (partition pruning). Too fine a partitioning gives thousands of tiny files: more metadata than data, and each file means a separate open (and in S3, a separate request).
    7. Repeating the load gives the same result. Replace the local file or run DELETE and INSERT in one transaction.
    8. So that nothing is lost silently: the loss is visible and can be counted, you can look into the source, fix the rule and reload (bronze is still there).
    9. Facts are events with numbers, a long table (order, amount). Dimensions are descriptions you group and filter by (restaurant, courier, date).
    10. When many clients write small transactions at the same time (a service backend): use PostgreSQL there. Only one process can open a `.duckdb` file for writing; for petabytes on a cluster, use Spark, Trino or cloud warehouses.

“So what did you tell Marta Petrivna?” Anna asked.

“I gave her the order number and showed her which total included it.”

“That was it?”

“No. She asked to see another one. This time I knew which table to open.”

### What's next

Next comes [Parquet File Format, DuckDB and Data Lake Architecture](duckdb_parquet_datalake.md), a reference chapter about DuckDB, Parquet and the data lake: how DuckDB runs a query inside, how a Parquet file is built, the lakehouse and scale from gigabytes to petabytes. After it comes [Streamlit vs Dash: Which Is Better for a Python Dashboard](dashboards/index.md).

- [10. Monday at 8:47](https://nikoriak.dev/data-science-visualization/en/05_duckdb_10_report/)
- [Data analysis with pandas](intro_pandas.md): charts and a Dash app that you can build straight from the gold data marts (`pd.read_parquet` or `duckdb.sql(...).df()`).
- If a FastAPI backend writes orders into PostgreSQL, a nightly export into the lake is a natural continuation of the pipeline on this page.

## Documentation and sources

- DuckDB: [Why DuckDB](https://duckdb.org/why_duckdb); [Python API](https://duckdb.org/docs/stable/clients/python/overview); [SQL on Pandas](https://duckdb.org/docs/stable/guides/python/sql_on_pandas); [SQL on Apache Arrow](https://duckdb.org/docs/stable/guides/python/sql_on_arrow); [Friendly SQL](https://duckdb.org/docs/stable/sql/dialect/friendly_sql); [Window functions](https://duckdb.org/docs/stable/sql/functions/window_functions); [QUALIFY](https://duckdb.org/docs/stable/sql/query_syntax/qualify); [PIVOT](https://duckdb.org/docs/stable/sql/statements/pivot); [SUMMARIZE](https://duckdb.org/docs/stable/guides/meta/summarize); [EXPLAIN ANALYZE](https://duckdb.org/docs/stable/guides/meta/explain_analyze); [COPY](https://duckdb.org/docs/stable/sql/statements/copy)
- Files in DuckDB: [CSV](https://duckdb.org/docs/stable/data/csv/overview); [JSON](https://duckdb.org/docs/stable/data/json/overview); [Parquet](https://duckdb.org/docs/stable/data/parquet/overview); [Hive partitioning](https://duckdb.org/docs/stable/data/partitioning/hive_partitioning); [Partitioned writes](https://duckdb.org/docs/stable/data/partitioning/partitioned_writes); [File formats — performance](https://duckdb.org/docs/stable/guides/performance/file_formats); [S3 API (httpfs)](https://duckdb.org/docs/stable/core_extensions/httpfs/s3api); [Concurrency](https://duckdb.org/docs/stable/connect/concurrency)
- Formats: [Apache Parquet documentation](https://parquet.apache.org/docs/) and [File Format](https://parquet.apache.org/docs/file-format/); [Apache Arrow for Python](https://arrow.apache.org/docs/python/); [pandas.read_parquet](https://pandas.pydata.org/docs/reference/api/pandas.read_parquet.html)
- Table formats: [Apache Iceberg](https://iceberg.apache.org/docs/latest/); [Delta Lake](https://docs.delta.io/latest/index.html); [DuckLake](https://ducklake.select/)
- Modelling and architecture: [Kimball Group — Dimensional Modeling Techniques](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/) (facts, dimensions, star schema); [Databricks — Medallion architecture](https://www.databricks.com/glossary/medallion-architecture)
- Python: [sqlite3](https://docs.python.org/3/library/sqlite3.html)
