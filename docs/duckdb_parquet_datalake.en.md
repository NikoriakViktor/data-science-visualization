# Parquet File Format, DuckDB and Data Lake Architecture

[5. What CSV, Parquet and JSON preserve](https://nikoriak.dev/data-science-visualization/en/05_duckdb_05_formats/) · [6. Data lakes and partitioning](https://nikoriak.dev/data-science-visualization/en/05_duckdb_06_partitions/) · [7. From bronze to silver and quarantine](https://nikoriak.dev/data-science-visualization/en/05_duckdb_07_cleaning/) · [8. Loading the same day twice](https://nikoriak.dev/data-science-visualization/en/05_duckdb_08_reload/) · [9. Star schema and gold data marts](https://nikoriak.dev/data-science-visualization/en/05_duckdb_09_star/) · [10. Monday at 8:47](https://nikoriak.dev/data-science-visualization/en/05_duckdb_10_report/)

**In short.** Parquet is a file format that keeps data by columns, not by rows, and remembers their types. The file is divided into row groups with a minimum and a maximum for each, so DuckDB skips the groups it does not need and reads only the necessary columns. Data lakes are built on such files.

What we already have: in [Chapter 5](05_duckdb_data_lake.ipynb) Anna built a data lake for the logs of "Smachno" and "Taxi", and the [chapter overview](intro_duckdb.md) collected that road on one page. This page is a reference: there is no story, but it goes deeper into how DuckDB runs a query inside, how a Parquet file is built, how to build lake directories and where the limits of DuckDB are. Read it from start to finish, or come back to a section when you need it.

---

## 1. What DuckDB is and what problem it solves

**DuckDB** is a modern embedded (in-process) relational DBMS designed specifically for **analytical data processing (OLAP)**.

Earlier, analyzing large datasets required:

- heavy Apache Spark or Hadoop clusters
- separate data warehouse servers (Snowflake, BigQuery, Redshift)

DuckDB solves this problem. It gives you the analytical power of a full data warehouse in the form of a light library that runs **inside your Python process**, a Jupyter Notebook or a CLI, without any server.

```mermaid
graph LR
    subgraph "Traditional approach (before DuckDB)"
        A[Raw data] --> B[ETL process]
        B --> C[Server<br/>Spark / Warehouse]
        C --> D[Analysis]
    end

    subgraph "DuckDB approach"
        E[Parquet / CSV / S3] --> F[DuckDB<br/>in-process]
        F --> G[Analysis]
    end

    style F fill:#f4a261,color:#000
    style C fill:#e76f51,color:#fff
```

---

## 2. OLTP vs OLAP: DuckDB vs PostgreSQL

```mermaid
graph TB
    subgraph OLTP["OLTP — PostgreSQL"]
        direction TB
        P1[Many short transactions]
        P2[INSERT / UPDATE / DELETE]
        P3[Row storage]
        P4[Separate server]
        P1 --> P2 --> P3 --> P4
    end

    subgraph OLAP["OLAP — DuckDB"]
        direction TB
        D1[Complex analytical queries]
        D2[SELECT / GROUP BY / JOIN]
        D3[Column storage]
        D4[In-process, no server]
        D1 --> D2 --> D3 --> D4
    end

    style OLTP fill:#457b9d,color:#fff
    style OLAP fill:#f4a261,color:#000
```

| Feature | PostgreSQL (OLTP) | DuckDB (OLAP) |
|---|---|---|
| Optimized for | Transactions | Analytics |
| Storage format | Row-oriented | Column-oriented |
| How it runs | A separate server | Inside the process (in-process) |
| Concurrent queries | Many | A few complex ones |
| Typical query | `INSERT`, `UPDATE` | `GROUP BY`, `JOIN`, aggregates |

---

## 3. Column storage: why it is fast

Traditional databases store data as **rows**: all the fields of one record are together. Analytical systems (such as DuckDB and Parquet) store data as **columns**: all the values of one column are together.

```mermaid
graph TD
    subgraph ROW["Row storage (CSV, PostgreSQL)"]
        direction LR
        R1["[id=1, name=Anna, sales=500]"]
        R2["[id=2, name=Bob,  sales=750]"]
        R3["[id=3, name=Carl, sales=300]"]
    end

    subgraph COL["Column storage (Parquet, DuckDB)"]
        direction LR
        C1["id:   [1, 2, 3]"]
        C2["name: [Anna, Bob, Carl]"]
        C3["sales:[500, 750, 300]"]
    end

    Q["SELECT SUM(sales) FROM table"] --> COL
    Q -. "reads ALL the data" .-> ROW

    style COL fill:#2a9d8f,color:#fff
    style ROW fill:#e76f51,color:#fff
    style Q fill:#264653,color:#fff
```

**The benefit:** for the query `SELECT SUM(sales)`, a column database reads only the `sales` column and ignores `id` and `name`. With millions of rows, this is the difference between seconds and minutes.

---

## 4. DuckDB architecture: the internal pipeline

```mermaid
flowchart TD
    SQL["SQL query"] --> PARSER

    subgraph ENGINE["DuckDB Engine"]
        PARSER["Parser\n(syntax)"]
        BINDER["Binder\n(tables, types)"]
        LOG_PLAN["Logical Planner\n(logical plan)"]
        OPTIMIZER["Optimizer\n(predicate pushdown,\njoin reordering)"]
        PHYS_PLAN["Physical Planner\n(physical plan)"]
        RUNTIME["Runtime\n(vectorized processing)"]

        PARSER --> BINDER
        BINDER --> LOG_PLAN
        LOG_PLAN --> OPTIMIZER
        OPTIMIZER --> PHYS_PLAN
        PHYS_PLAN --> RUNTIME
    end

    RUNTIME --> RESULT["Result"]

    subgraph STORAGE["Data storage"]
        direction LR
        F1[".parquet"]
        F2[".csv"]
        F3["S3 / HTTP"]
        F4["pandas / Arrow"]
    end

    RUNTIME <--> STORAGE

    style ENGINE fill:#264653,color:#fff
    style RUNTIME fill:#f4a261,color:#000
    style OPTIMIZER fill:#2a9d8f,color:#fff
```

### Key components:

| Component | Role |
|---|---|
| **Parser** | Checks SQL for syntax errors |
| **Binder** | Checks that tables, columns and types exist |
| **Logical Planner** | Builds the logical execution plan |
| **Optimizer** | Applies optimizations: predicate pushdown, JOIN reordering |
| **Physical Planner** | Turns the logical plan into physical operations |
| **Runtime** | Vectorized parallel processing on all CPU cores |

---

## 5. Vectorized execution

Instead of processing **one row** at a time, DuckDB processes **vectors of 2048 values** at once.

```mermaid
graph LR
    subgraph ROW_PROC["Row processing"]
        direction TB
        R1["Row 1 → CPU"] --> R2["Row 2 → CPU"] --> R3["...N rows → CPU"]
    end

    subgraph VEC_PROC["Vectorized processing (DuckDB)"]
        direction TB
        V1["Vector 1: 2048 values → CPU"] --> V2["Vector 2: 2048 values → CPU"]
    end

    ROW_PROC -. "slow" .-> RESULT["Result"]
    VEC_PROC -- "fast (SIMD)" --> RESULT

    style VEC_PROC fill:#2a9d8f,color:#fff
    style ROW_PROC fill:#e76f51,color:#fff
```

**Benefits of vectorization:**

- Vectors fit into the CPU cache → minimal access to RAM
- SIMD instructions process several values in one processor cycle
- Less execution overhead compared with the row model

---

## 6. The query pipeline: SCAN → FILTER → AGGREGATE

```mermaid
flowchart LR
    FILE["parquet file\non disk / S3"]

    subgraph PIPELINE["Query Pipeline"]
        direction LR
        SCAN["SEQ_SCAN\n(reading columns)"]
        FILTER["FILTER\n(WHERE condition)"]
        AGG["PERFECT_HASH\nGROUP_BY\n(aggregation)"]
    end

    RESULT["Result"]

    FILE -- "only the needed\ncolumns" --> SCAN
    SCAN -- "vector of\n2048 rows" --> FILTER
    FILTER -- "filtered\nvectors" --> AGG
    AGG --> RESULT

    style SCAN fill:#457b9d,color:#fff
    style FILTER fill:#2a9d8f,color:#fff
    style AGG fill:#f4a261,color:#000
```

**Late materialization:** DuckDB loads full rows into memory only when they are really needed. Until then it works only with indexes and metadata.

---

## 7. Apache Parquet: the file format

**Apache Parquet** is an open column-oriented file format designed to store and read analytical data efficiently.

### The hierarchical structure of a Parquet file

```mermaid
graph TD
    FILE["📄 Parquet File"]

    FILE --> RG1["Row Group 1\n(horizontal partition)"]
    FILE --> RG2["Row Group 2"]
    FILE --> META["📋 File Footer\n(schema metadata,\nstatistics)"]

    RG1 --> CC1["Column Chunk: id\n[1, 2, 3, ...]"]
    RG1 --> CC2["Column Chunk: name\n[Anna, Bob, ...]"]
    RG1 --> CC3["Column Chunk: sales\n[500, 750, ...]"]

    CC1 --> PG1["Page\n(min:1, max:1000)"]
    CC1 --> PG2["Page\n(min:1001, max:2000)"]

    CC2 --> PG3["Page\n(dictionary encoded)"]

    style FILE fill:#264653,color:#fff
    style META fill:#e9c46a,color:#000
    style RG1 fill:#457b9d,color:#fff
    style RG2 fill:#457b9d,color:#fff
```

### Key Parquet concepts:

| Level | Description |
|---|---|
| **File** | The whole file with metadata in the footer |
| **Row Group** | A horizontal partition (~1M rows), the unit of parallel processing |
| **Column Chunk** | All values of one column within a Row Group |
| **Page** | The smallest unit (compression + encoding) |
| **Footer** | Metadata: schema, min/max statistics for every column in every Row Group |

---

## 8. Parquet optimizations: Predicate Pushdown and Column Pruning

```mermaid
flowchart TD
    QUERY["SELECT SUM(sales)\nFROM data.parquet\nWHERE year = 2023"]

    subgraph PARQUET["Parquet File"]
        META["Footer: metadata\nRG1: year min=2020, max=2021\nRG2: year min=2022, max=2023\nRG3: year min=2024, max=2025"]
        RG1["Row Group 1\n(2020–2021)"]
        RG2["Row Group 2\n(2022–2023)"]
        RG3["Row Group 3\n(2024–2025)"]
    end

    QUERY --> META
    META -- "❌ SKIP\n(max=2021 < 2023)" --> RG1
    META -- "✅ WE READ\nonly the columns\nyear + sales" --> RG2
    META -- "❌ SKIP\n(min=2024 > 2023)" --> RG3

    style QUERY fill:#264653,color:#fff
    style META fill:#e9c46a,color:#000
    style RG1 fill:#e76f51,color:#fff
    style RG2 fill:#2a9d8f,color:#fff
    style RG3 fill:#e76f51,color:#fff
```

**Column Pruning (Projection Pushdown):** we read only the needed columns (`year`, `sales`) and ignore the rest.

**Predicate pushdown** moves a query condition closer to the scan. If minimum and maximum values are available, the engine can prune groups that cannot match. For the 2023 query, imagine the second group contained only 2022 and 2024. The bounds span 2023. Is there a single sale from that year?

“None,” Solomiia said. “But I couldn’t prove it from the bounds alone. I’d have to check the rows.”

### Encoding and compression

```mermaid
flowchart LR
    RAW["Raw data\n[A, A, A, B, B, C]"]
    --> ENC["Encoding\nRLE: 3×A, 2×B, 1×C\nDictionary encoding"]
    --> COMP["Compression\nSnappy / Gzip / Zstd"]
    --> STORED["💾 Stored\non disk"]

    style RAW fill:#457b9d,color:#fff
    style ENC fill:#2a9d8f,color:#fff
    style COMP fill:#f4a261,color:#000
    style STORED fill:#264653,color:#fff
```

---

## 9. Data Lake architecture with DuckDB

```mermaid
graph TB
    subgraph SOURCES["Data sources"]
        S1["IoT sensors"]
        S2["Application logs"]
        S3["Transactional DBs"]
        S4["External APIs"]
    end

    subgraph LAKE["☁️ Data Lake (Amazon S3 / GCS / Azure Blob)"]
        direction LR
        RAW["Raw Zone\n(raw data)"]
        SILVER["Silver Zone\n(cleaned Parquet)"]
        GOLD["Gold Zone\n(aggregated Parquet)"]
        RAW --> SILVER --> GOLD
    end

    subgraph COMPUTE["Compute"]
        DUCK["🦆 DuckDB\n(httpfs extension)"]
        SPARK["Apache Spark\n(for large-scale ETL)"]
    end

    subgraph CONSUME["Consumption"]
        DS["Data Scientists\n(Jupyter + DuckDB)"]
        BI["BI tools\n(Tableau, Metabase)"]
        APP["Applications"]
    end

    SOURCES --> RAW
    LAKE --> COMPUTE
    DUCK -- "SQL queries\ndirectly to S3" --> GOLD
    COMPUTE --> CONSUME

    style LAKE fill:#264653,color:#fff
    style DUCK fill:#f4a261,color:#000
    style GOLD fill:#2a9d8f,color:#fff
    style SILVER fill:#457b9d,color:#fff
```

### How DuckDB works with a Data Lake

1. **The `httpfs` extension** lets DuckDB read files directly from S3/HTTP without downloading them
2. **Predicate pushdown**: filters are applied at the level of Parquet metadata, before the data is read
3. **HTTP Range Requests**: only the needed bytes of particular Column Chunks are downloaded
4. **No permanent server**: there is no cost for an idle cluster, you pay only for running the query

---

## 10. Basic DuckDB SQL queries

### Reading files "on the fly"

```sql
-- CSV with automatic schema detection
SELECT * FROM read_csv_auto('data.csv');

-- Parquet file
SELECT * FROM read_parquet('data.parquet');

-- Several JSON files at once
SELECT * FROM read_json_auto(['file1.json', 'file2.json']);

-- A query straight to Amazon S3 (needs the httpfs extension)
SELECT * FROM 's3://my-bucket/data/sales.parquet';
```

### Creating tables and importing

```sql
-- A table from CSV
CREATE TABLE sales AS SELECT * FROM read_csv_auto('sales.csv');

-- Loading Parquet into a table
COPY sales FROM 'data.parquet' (FORMAT PARQUET);
```

### Exploratory data analysis (EDA)

```sql
-- Table structure
DESCRIBE sales;

-- Statistics for all columns (min, max, avg, number of unique values)
SUMMARIZE sales;
```

### GROUP BY ALL and FILTER in aggregations

```sql
-- GROUP BY ALL groups by all non-aggregated columns automatically
SELECT department, region, SUM(amount)
FROM sales
GROUP BY ALL;

-- FILTER inside an aggregate, instead of a complex CASE WHEN
SELECT
    COUNT(*)                                    AS total_sales,
    SUM(amount) FILTER (WHERE region = 'EU')   AS eu_sales,
    SUM(amount) FILTER (WHERE region = 'US')   AS us_sales
FROM sales;
```

### ASOF JOIN for time series

`ASOF JOIN` joins every record with the **nearest earlier** record in another table. This is essential for analyzing irregular time series (stock quotes, sensor data).

```sql
-- Attach the price at the moment of every transaction
SELECT s.time, s.amount, p.price
FROM sales s
ASOF JOIN prices p ON p.time <= s.time;
```

```mermaid
gantt
    title ASOF JOIN: joining transactions with quotes
    dateFormat HH:mm
    axisFormat %H:%M

    section Prices
    price=100 :milestone, 09:00, 0m
    price=105 :milestone, 09:15, 0m
    price=110 :milestone, 09:45, 0m

    section Transactions (sales)
    sale→price=100 :09:05, 5m
    sale→price=105 :09:20, 5m
    sale→price=105 :09:35, 5m
    sale→price=110 :09:50, 5m
```

### Window functions

```sql
-- Moving average over 7 days
SELECT
    date,
    sales,
    AVG(sales) OVER (
        ORDER BY date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS moving_avg_7d
FROM daily_sales;

-- Ranking inside every department
SELECT
    name,
    department,
    salary,
    DENSE_RANK() OVER (PARTITION BY department ORDER BY salary DESC) AS rank
FROM employees;
```

### Exporting results

```sql
-- Export to Parquet with SNAPPY compression
COPY (SELECT * FROM sales WHERE year = 2023)
TO 'output_2023.parquet' (FORMAT PARQUET, CODEC 'SNAPPY');

-- Export of the whole database
EXPORT DATABASE 'backup_dir' (FORMAT PARQUET);
```

---

## 11. DuckDB in the Python / Data Science ecosystem

```mermaid
graph LR
    subgraph PYTHON["Python process"]
        PANDAS["pandas\nDataFrame"]
        POLARS["polars\nDataFrame"]
        ARROW["Apache Arrow\n(zero-copy)"]
        DUCK["🦆 DuckDB"]

        PANDAS <-- "zero-copy" --> DUCK
        POLARS <-- "zero-copy" --> DUCK
        ARROW <-- "zero-copy" --> DUCK
    end

    subgraph FILES["Data"]
        PARQUET[".parquet"]
        CSV[".csv"]
        S3["☁️ S3 / HTTP"]
    end

    FILES --> DUCK

    style DUCK fill:#f4a261,color:#000
    style PYTHON fill:#264653,color:#fff
```

```python
import duckdb
import pandas as pd

# A query to a pandas DataFrame straight through SQL
df = pd.read_csv('sales.csv')
result = duckdb.query("SELECT region, SUM(amount) FROM df GROUP BY ALL").df()

# A query to Parquet on S3
duckdb.execute("INSTALL httpfs; LOAD httpfs;")
result = duckdb.query("SELECT * FROM 's3://bucket/data.parquet' LIMIT 100").df()
```

**Which stop is within 10 km of the centre of Kyiv?**

“Both,” Anna said. “I moved each point by a tenth of a degree.”

“Then why does the driver say the northern stop is farther away?” Solomiia drew two meridians. “What happens to the gap between them as you go north?”

Use two fictional stops and measure straight across the Earth’s surface, ignoring roads. DuckDB’s [ST_Distance_Sphere](https://duckdb.org/docs/current/core_extensions/spatial/functions#st_distance_sphere) takes WGS84 points in **latitude, longitude** order and returns metres. Filter before rounding.

```sql
INSTALL spatial; LOAD spatial;

WITH points(name, lat, lon) AS (
    VALUES ('east', 50.4501, 30.6234),
           ('north', 50.5501, 30.5234)
), distances AS (
    SELECT name, ST_Distance_Sphere(
        ST_Point2D(50.4501, 30.5234),
        ST_Point2D(lat, lon)
    ) AS distance_m
    FROM points
)
SELECT name, round(distance_m / 1000, 2) AS dist_km
FROM distances
WHERE distance_m <= 10000;
```

Only `east` qualifies at 7.08 km. Remove the last line to see `north` at 11.12 km. Now try an 8 km limit. Would you promise the driver an 8 km trip without checking the road map?

---

## 12. Data Lake: Schema-on-Read vs Schema-on-Write

### Two paradigms of storing and processing data

```mermaid
flowchart LR
    subgraph ETL["ETL (Schema-on-Write)\nTraditional Data Warehouse"]
        direction TB
        SRC1["Source"] --> E["Extract"]
        E --> T["Transform\n(cleaning, schema)"]
        T --> L["Load\n(into the DB)"]
        L --> Q1["SELECT ..."]
    end

    subgraph ELT["ELT (Schema-on-Read)\nData Lake + DuckDB"]
        direction TB
        SRC2["Source"] --> EX["Extract"]
        EX --> LO["Load\n(raw data to S3)"]
        LO --> TR["Transform on Query\n(DuckDB reads the schema from Parquet)"]
        TR --> Q2["SELECT ..."]
    end

    style ETL fill:#e76f51,color:#fff
    style ELT fill:#2a9d8f,color:#fff
```

| | Schema-on-Write (ETL) | Schema-on-Read (ELT) |
|---|---|---|
| When the schema is defined | Before loading | At query time |
| Where the data is stored | In the DB (its own storage) | S3 / Parquet "as is" |
| Flexibility | Low (changing the schema = migration) | High (we see the schema from metadata) |
| Tools | PostgreSQL, MySQL, Redshift | DuckDB, Spark, Athena |
| Time to the first query | Long (ETL pipeline) | Right after ingestion |

**Apache Parquet** is the foundation of Schema-on-Read: every `.parquet` file contains a self-describing schema in the Footer, so DuckDB (and Spark, and Athena) can read the structure **without a prior `CREATE TABLE`**.

---

## 13. DuckDB vs a traditional database: a practical comparison

### The traditional approach (Schema-on-Write / ETL)

```sql
-- 1. First we define the schema
CREATE TABLE sales (id INT, amount DECIMAL, date DATE);

-- 2. We load the data (copying into the internal storage of the DB)
COPY sales FROM 'sales_data.csv';

-- 3. Only now can we do the analysis
SELECT SUM(amount) FROM sales WHERE date > '2023-01-01';
```

### The DuckDB Data Lake approach (Schema-on-Read / ELT)

```sql
-- Install the extension for working with S3
INSTALL httpfs;
LOAD httpfs;

-- A query straight to Parquet on S3: no CREATE TABLE, no copying of data.
-- DuckDB reads the schema from the Parquet metadata automatically
-- and downloads only the columns amount and date.
SELECT SUM(amount)
FROM 's3://my-data-lake/sales/2023/sales_data.parquet'
WHERE date > '2023-01-01';
```

```mermaid
sequenceDiagram
    participant User
    participant DuckDB
    participant S3 as S3 (Parquet)

    User->>DuckDB: SELECT SUM(amount) WHERE date > '2023-01-01'
    DuckDB->>S3: GET Footer (metadata, min/max statistics)
    S3-->>DuckDB: Row Group stats
    DuckDB->>DuckDB: Predicate pushdown:<br/>skip Row Groups where max_date < 2023-01-01
    DuckDB->>S3: HTTP Range Request<br/>(only the columns amount + date)
    S3-->>DuckDB: Column Chunks (minimum of bytes)
    DuckDB->>DuckDB: Filter + Aggregate
    DuckDB-->>User: SUM = 1_234_567.89
```

---

## 14. Glob patterns and Views over a Data Lake

If you have **thousands of Parquet files** in a Data Lake, DuckDB lets you query them as one table:

```sql
-- Reading all Parquet files in a directory recursively
SELECT COUNT(*) FROM 's3://my-data-lake/sales/*/*.parquet';

-- A virtual View over the whole Data Lake, without copying data
CREATE OR REPLACE VIEW all_sales AS
FROM 's3://my-data-lake/sales/*/*.parquet';

-- Analytics through the View as through an ordinary table
SELECT
    DATE_TRUNC('month', date) AS month,
    SUM(amount)               AS total_revenue
FROM all_sales
GROUP BY ALL
ORDER BY month;
```

```mermaid
graph TB
    VIEW["VIEW all_sales\n(virtual table)"]

    VIEW --> F1["s3://.../sales/2022/*.parquet"]
    VIEW --> F2["s3://.../sales/2023/*.parquet"]
    VIEW --> F3["s3://.../sales/2024/*.parquet"]

    F1 --> RG1["Row Groups"]
    F2 --> RG2["Row Groups"]
    F3 --> RG3["Row Groups"]

    QUERY["SELECT SUM(amount)\nWHERE year=2023"] --> VIEW
    QUERY -. "DuckDB skips\n2022 and 2024" .-> F1
    QUERY -- "reads only\nthis file" --> F2
    QUERY -. "DuckDB skips\n2022 and 2024" .-> F3

    style VIEW fill:#f4a261,color:#000
    style F2 fill:#2a9d8f,color:#fff
    style QUERY fill:#264653,color:#fff
```

---

## 15. Data Lake in detail

A **data lake** brings together files from different sources and the results of processing them. The fund keeps incoming logs separate from cleaned tables. Reproducing a run requires the source version, processing rules and event cutoff. A file extension alone can’t tell you whether the data has been cleaned. Ihor could send the original records as Parquet too.

| Data type | Examples |
|---|---|
| **Structured** | Relational tables, CSV, Parquet |
| **Semi-structured** | JSON, XML |
| **Unstructured** | Images, audio, video, logs |

For incoming CSV files the fund uses **schema-on-read**. At read time we decide which fields to interpret as dates or amounts. Parquet already records field types in the file. We still check that those types match what the report expects.

---

Anna was about to close her laptop when a message came in from the front.

> **Maksym**
>
> Remember the film we were late for?

> **Anna**
>
> We weren’t late. You asked if I wanted to walk a little longer.

> **Maksym**
>
> I still have no idea what was playing.

Neither did Anna. But she could still point to the crossing where they’d first held hands.

## 16. Medallion Architecture

Marta Petrivna handed back the sheet with two amounts.

“Which one do I copy? And where can I check the difference once you’ve gone home?”

Solomiia reached to circle the second figure, then stopped.

“Both reports show 4,955 orders. If I leave you just these sheets you’ll never know what was returned.”

Anna turned the sheet over.

“If it were your purchase, what would you look for in your wallet?”

“The receipt. Here it is, number one. Delivered in the first file, returned in the correction. I’ll leave you a link to the order, the date and the log version.”

Solomiia traced the contribution in **Gold** back to the checked order in **Silver**, then to both versions of the log in **Bronze**. This arrangement is called **medallion architecture**. Quarantine holds records that failed validation along with the reasons. An unknown amount needs clarification. A valid return stays in Silver with its new status.

```mermaid
flowchart LR
    subgraph SOURCES["Sources"]
        IOT["IoT sensors"]
        LOGS["Logs"]
        DB["Transactional DBs"]
        API["External APIs"]
    end

    subgraph LAKE["☁️ Data Lake (S3 / Azure Blob / GCS)"]
        direction TB

        subgraph BRONZE["🥉 Bronze (Raw)"]
            B1["Raw data\noriginal format\nminimal processing"]
        end

        subgraph SILVER["🥈 Silver (Cleaned)"]
            S1["Checked data\nduplicates removed\nstandardized format\nParquet"]
        end

        subgraph GOLD["🥇 Gold (Curated)"]
            G1["Aggregated data\nKPIs, reports\nfully ready for BI"]
        end

        BRONZE --> SILVER --> GOLD
        BRONZE --> Q["Quarantine · record and reason"]
    end

    subgraph CONSUME["Consumption"]
        BI["📊 BI / Dashboards"]
        DS["🔬 Data Science / ML"]
        APP["⚙️ Applications"]
    end

    SOURCES --> BRONZE
    GOLD --> BI
    SILVER --> DS
    GOLD --> APP

    style BRONZE fill:#cd7f32,color:#fff
    style SILVER fill:#c0c0c0,color:#000
    style GOLD fill:#ffd700,color:#000
    style LAKE fill:#264653,color:#fff
```

### Features of each layer:

| Layer | Data | Transformation | Who uses it |
|---|---|---|---|
| **Bronze** | Raw, unchanged | Minimal | Data engineers |
| **Silver** | Cleaned, checked | Deduplication, typing | Data Scientists, ML |
| **Gold** | Aggregated, ready | Full business logic | BI, analysts, end applications |

---

On Friday outside the cinema Taras handed Solomiia the tickets.

“I got us two seats on the aisle. You said you like sitting there.”

“I said I like the aisle when I come on my own.”

She slipped her arm through his.

“Tonight I’d be happy right in the middle.”

That evening another message reached Anna from the front.

> **Maksym**
>
> I remember now. You were the one who took my hand at that crossing.

> **Anna**
>
> You’d already let the light turn green three times.

## 17. Data Swamp

```mermaid
graph LR
    subgraph GOOD["✅ A healthy Data Lake"]
        G1["Metadata catalog"] --> G2["Tagging and description"]
        G2 --> G3["Quality control"]
        G3 --> G4["Managed schema"]
        G4 --> G5["We find it and trust it"]
    end

    subgraph BAD["❌ Data Swamp"]
        B1["Data without metadata"] --> B2["Nobody knows\nwhat is where"]
        B2 --> B3["No quality\ncontrol"]
        B3 --> B4["Conflicting schemas"]
        B4 --> B5["Data turns into junk"]
    end

    style GOOD fill:#2a9d8f,color:#fff
    style BAD fill:#e76f51,color:#fff
```

**Why a Data Swamp appears:**

- Datasets are not catalogued or described
- There is no metadata management
- Access control is unclear
- Data is stored without documentation of its origin

**Solutions:** Apache Atlas, AWS Glue Data Catalog, Delta Lake, Apache Iceberg.

---

## 18. Data Lake use cases

```mermaid
mindmap
  root((Data Lake\nuse cases))
    IoT and streaming data
      Sensor telemetry
      Real-time data
      No schema limits
    Marketing
      Customer transactions
      Behaviour on social media
      Personalized campaigns
    Data Science and ML
      Raw data to search for patterns
      Training AI models
      Freedom to explore
    Archiving
      Low storage cost
      Historical data for audits
      Future analysis
    Corporate analytics
      A single source of truth
      Breaking down silos between departments
      BI and dashboards
```

---

## 19. Data Lakehouse: a hybrid architecture

A **Data Lakehouse** combines the flexibility of a Data Lake with the reliability of a Data Warehouse:

```mermaid
graph TB
    subgraph DW["Data Warehouse (traditional)"]
        DW1["✅ ACID transactions\n✅ High performance\n✅ Data quality\n❌ Expensive\n❌ Only structured data\n❌ Vendor lock-in"]
    end

    subgraph DL["Data Lake (traditional)"]
        DL1["✅ Cheap storage\n✅ Any data types\n✅ Flexibility\n❌ Data Swamp risk\n❌ No ACID\n❌ Weak data quality"]
    end

    subgraph LH["🏠 Data Lakehouse"]
        LH1["✅ ACID transactions\n✅ Cheap cloud storage\n✅ Any data types\n✅ Open formats\n✅ Versioning (Time Travel)\n✅ Data quality control"]
    end

    DW -- "flexibility +" --> LH
    DL -- "reliability +" --> LH

    style DW fill:#457b9d,color:#fff
    style DL fill:#e9c46a,color:#000
    style LH fill:#2a9d8f,color:#fff
```

### How it works technically

At the base of a Lakehouse there is cheap object storage (S3/GCS) + a **transactional metadata management layer** on top of Parquet files:

```mermaid
flowchart TB
    subgraph LAKEHOUSE["Data Lakehouse Stack"]
        direction TB

        BI_LAYER["📊 BI / ML / SQL tools\n(DuckDB, Spark, Tableau, dbt)"]

        subgraph TXN["Transaction layer (open formats)"]
            DELTA["Delta Lake"]
            ICEBERG["Apache Iceberg"]
            HUDI["Apache Hudi"]
        end

        subgraph STORAGE["☁️ Object storage"]
            direction LR
            PARQUET1["Parquet files\n(Bronze)"]
            PARQUET2["Parquet files\n(Silver)"]
            PARQUET3["Parquet files\n(Gold)"]
        end

        META["📋 Transaction log\n(_delta_log / metadata)"]

        BI_LAYER --> TXN
        TXN --> STORAGE
        TXN <--> META
    end

    style TXN fill:#264653,color:#fff
    style STORAGE fill:#457b9d,color:#fff
    style META fill:#e9c46a,color:#000
```

### What the transactional layer adds to Parquet:

| Capability | Description |
|---|---|
| **ACID transactions** | Safe simultaneous reads and writes without damaging data |
| **Time Travel** | Access to earlier versions of data (`VERSION AS OF 5`) |
| **Schema Evolution** | Adding/changing columns without rewriting all files |
| **Quality control** | Keeps "junk" data out |
| **Z-ordering** | Physical clustering of data to speed up queries |

### Benefits of the Lakehouse:

```mermaid
graph LR
    subgraph BENEFITS["Benefits of the Data Lakehouse"]
        B1["One system\nfor all tasks\n(BI + ML + ETL)"]
        B2["No data\nduplication between\nLake and Warehouse"]
        B3["Open formats,\nno lock-in\nto a vendor"]
        B4["Cheap storage +\nfast queries"]
    end

    style BENEFITS fill:#2a9d8f,color:#fff
```

### Comparing the architectures:

| | Data Warehouse | Data Lake | Data Lakehouse |
|---|---|---|---|
| Storage | Proprietary | Object Storage | Object Storage |
| Format | Internal | Any (CSV, Parquet) | Parquet + transaction layer |
| ACID | ✅ | ❌ | ✅ |
| Data types | Structured | All | All |
| Cost | High | Low | Low |
| Versioning | Limited | ❌ | ✅ (Time Travel) |
| Examples | Snowflake, BigQuery | S3 + Spark | Delta Lake, Iceberg, Hudi |

---

## 20. How to build Parquet file directories properly

### Hive-style partitioning is the basis of efficient access

DuckDB (like Spark, Athena and Presto) supports **Hive-style partition pruning**: if the directory structure follows the `key=value` convention, DuckDB **automatically skips** the unneeded folders before reading any files.

```
s3://my-lake/sales/year=2023/month=07/day=15/data.parquet
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^
                  DuckDB reads this as a WHERE condition
```

```mermaid
flowchart TD
    ROOT["s3://my-lake/sales/"]

    ROOT --> Y22["year=2022/"]
    ROOT --> Y23["year=2023/"]
    ROOT --> Y24["year=2024/"]

    Y23 --> M01["month=01/"]
    Y23 --> M07["month=07/"]
    Y23 --> M12["month=12/"]

    M07 --> D14["day=14/\npart-0.parquet\n(128 MB)"]
    M07 --> D15["day=15/\npart-0.parquet\npart-1.parquet"]
    M07 --> D16["day=16/\npart-0.parquet"]

    QUERY["SELECT SUM(amount)\nWHERE year=2023 AND month=7"]

    QUERY -- "❌ SKIP" --> Y22
    QUERY -- "✅ WE READ" --> Y23
    QUERY -- "❌ SKIP" --> Y24
    Y23 -- "❌ SKIP" --> M01
    Y23 -- "✅ WE READ" --> M07
    Y23 -- "❌ SKIP" --> M12

    style Y22 fill:#e76f51,color:#fff
    style Y24 fill:#e76f51,color:#fff
    style M01 fill:#e76f51,color:#fff
    style M12 fill:#e76f51,color:#fff
    style Y23 fill:#2a9d8f,color:#fff
    style M07 fill:#2a9d8f,color:#fff
    style QUERY fill:#264653,color:#fff
```

### How to choose columns for partitioning

```mermaid
graph LR
    subgraph GOOD["✅ Good partition candidates"]
        G1["Date / time\nyear= month= day="]
        G2["Region / country\ncountry= region="]
        G3["Event type\nevent_type="]
        G4["Record status\nstatus="]
    end

    subgraph BAD["❌ Bad candidates"]
        B1["User ID\n(millions of unique values\n→ millions of folders)"]
        B2["Amount / price\n(continuous numbers)"]
        B3["Email\n(high cardinality)"]
        B4["UUID / hash"]
    end

    style GOOD fill:#2a9d8f,color:#fff
    style BAD fill:#e76f51,color:#fff
```

**Rule:** partition by columns with **low cardinality** (few unique values) that you **often filter by** in `WHERE`.

---

### The optimal file size

```mermaid
xychart-beta
    title "How Parquet file size affects performance"
    x-axis ["1 KB", "1 MB", "10 MB", "128 MB", "512 MB", "1 GB"]
    y-axis "Relative query speed" 0 --> 10
    bar [1, 2, 5, 10, 7, 4]
```

| File size | Problem | Recommendation |
|---|---|---|
| < 1 MB | **Small file problem**: millions of files → overhead of opening each one | ❌ Avoid |
| 10–50 MB | Acceptable for batch ETL | ✅ |
| **128–256 MB** | The optimal balance: one Row Group per file, maximum parallelism | ✅ Ideal |
| > 500 MB | Hard to rewrite, less read parallelism | ⚠️ Careful |
| > 1 GB | Impossible to update part of the file efficiently | ❌ |

---

### Recommended directory structure for different scenarios

#### Scenario 1: Logs / events (we often filter by date)

```
data-lake/
└── events/
    ├── year=2024/
    │   ├── month=01/
    │   │   ├── day=01/
    │   │   │   ├── part-00000.parquet   ← ~128 MB
    │   │   │   └── part-00001.parquet
    │   │   └── day=02/
    │   └── month=02/
    └── year=2025/
```

```sql
-- DuckDB reads the partition keys as columns automatically
SELECT event_type, COUNT(*)
FROM read_parquet('s3://data-lake/events/**/*.parquet', hive_partitioning=true)
WHERE year=2024 AND month=1
GROUP BY ALL;
```

#### Scenario 2: Multi-tenant data (filter by client and date)

```
data-lake/
└── transactions/
    ├── tenant_id=acme/
    │   ├── year=2024/month=01/data.parquet
    │   └── year=2024/month=02/data.parquet
    ├── tenant_id=globex/
    │   └── year=2024/month=01/data.parquet
    └── tenant_id=initech/
```

```sql
SELECT SUM(amount)
FROM read_parquet('s3://data-lake/transactions/**/*.parquet', hive_partitioning=true)
WHERE tenant_id = 'acme' AND year = 2024;
-- DuckDB skips all folders of the other tenant_id
```

#### Scenario 3: IoT / time series (high write frequency)

```
data-lake/
└── sensors/
    ├── device_type=temperature/
    │   ├── year=2024/month=01/
    │   │   └── hour=00/data.parquet    ← partitions by hour
    │   └── year=2024/month=01/
    │       └── hour=01/data.parquet
    └── device_type=pressure/
```

---

### The full directory architecture: Medallion + Hive Partitioning

```mermaid
graph TB
    subgraph S3["☁️ S3 Bucket: company-data-lake/"]
        direction TB

        subgraph BRONZE_DIR["bronze/"]
            B_RAW["orders/\n  source=shopify/\n    year=2024/month=07/\n      raw_001.json.gz\n  source=woocommerce/\n    year=2024/month=07/\n      raw_001.csv.gz"]
        end

        subgraph SILVER_DIR["silver/"]
            S_CLEAN["orders/\n  year=2024/\n    month=07/\n      day=01/part-0.parquet ✅\n      day=02/part-0.parquet ✅\n  (deduplicated, typed,\n   standard schema)"]
        end

        subgraph GOLD_DIR["gold/"]
            G_AGG["revenue_by_region/\n  year=2024/month=07/\n    summary.parquet\n\nproduct_rankings/\n  year=2024/month=07/\n    rankings.parquet"]
        end

        BRONZE_DIR --> SILVER_DIR --> GOLD_DIR
    end

    style BRONZE_DIR fill:#cd7f32,color:#fff
    style SILVER_DIR fill:#888,color:#fff
    style GOLD_DIR fill:#b8860b,color:#fff
```

---

### DuckDB: reading a partitioned directory

```sql
-- hive_partitioning=true: DuckDB reads year/month/day as columns
CREATE OR REPLACE VIEW orders AS
SELECT *
FROM read_parquet(
    's3://company-data-lake/silver/orders/**/*.parquet',
    hive_partitioning = true
);

-- Partition pruning works automatically
SELECT
    region,
    SUM(amount) AS revenue
FROM orders
WHERE year = 2024 AND month = 7
GROUP BY ALL
ORDER BY revenue DESC;

-- Let us check the physical plan: it shows which partitions are scanned
EXPLAIN SELECT SUM(amount) FROM orders WHERE year = 2024 AND month = 7;
```

---

## 21. Medallion Architecture: an architect's view

### A detailed diagram of data flows

```mermaid
flowchart TD
    subgraph INGEST["Ingestion Layer"]
        direction LR
        BATCH["Batch\n(daily ETL)"]
        STREAM["Streaming\n(Kafka / Kinesis)"]
        CDC["CDC\n(Change Data Capture\nfrom an OLTP DB)"]
    end

    subgraph BRONZE["🥉 Bronze Layer\n(Raw Zone)"]
        B1["Format: original\n(JSON, CSV, Avro)"]
        B2["Schema: not changed,\nno transformations"]
        B3["Partitioning:\nyear= / month= / day=\n+ source="]
        B4["Retention: forever\n(audit, replay)"]
    end

    subgraph SILVER["🥈 Silver Layer\n(Cleaned Zone)"]
        S1["Format: Parquet + Snappy"]
        S2["Transformations:\n• Deduplication\n• Column typing\n• Standard names\n• NULL handling\n• Basic validation"]
        S3["Partitioning:\nyear= / month= / day=\n(without source=)"]
        S4["Schema: fixed,\nversioned"]
    end

    subgraph GOLD["🥇 Gold Layer\n(Curated Zone)"]
        G1["Format: Parquet + Zstd\n(maximum compression)"]
        G2["Transformations:\n• Business aggregations\n• JOINs across domains\n• KPI calculations\n• Denormalization for BI"]
        G3["Partitioning:\nfor the specific use case"]
        G4["Updates: frequent\n(daily / hourly)"]
    end

    subgraph CONSUMERS["Consumers"]
        BI["📊 BI Tools\n(Tableau, Metabase)"]
        DS_ML["🔬 DS / ML\n(Jupyter + DuckDB)"]
        API_C["⚙️ API / App"]
        AUDIT["🔍 Audit / Compliance\n(Bronze only)"]
    end

    INGEST --> BRONZE
    BRONZE --> SILVER
    SILVER --> GOLD
    GOLD --> BI
    GOLD --> API_C
    SILVER --> DS_ML
    BRONZE --> AUDIT

    style BRONZE fill:#cd7f32,color:#fff
    style SILVER fill:#888,color:#fff
    style GOLD fill:#b8860b,color:#fff
    style INGEST fill:#264653,color:#fff
    style CONSUMERS fill:#457b9d,color:#fff
```

---

### What happens in each layer, in detail

#### Bronze: rules of the layer

```mermaid
flowchart LR
    IN["Input data\n(any format)"] --> BRONZE_RULE

    subgraph BRONZE_RULE["Bronze rules"]
        direction TB
        R1["✅ Keep AS-IS\n(no schema changes)"]
        R2["✅ Add\nmetadata columns:\n_ingested_at\n_source_system\n_file_name"]
        R3["✅ Partition\nby ingestion date\n(not the business date!)"]
        R4["❌ Do NOT apply\nbusiness logic"]
        R5["❌ Do NOT delete data\n(append only)"]
    end

    style BRONZE_RULE fill:#cd7f32,color:#fff
```

#### Silver: rules of the layer

```mermaid
flowchart LR
    subgraph SILVER_RULE["Silver rules"]
        direction TB
        R1["✅ One schema\nwhatever the source"]
        R2["✅ Idempotent\ntransformations\n(a repeated run = the same result)"]
        R3["✅ Deduplication\n(by business key + timestamp)"]
        R4["✅ Partition\nby business date\n(not the ingestion date)"]
        R5["❌ Do NOT do\ncomplex JOINs\nacross domains"]
        R6["❌ Do NOT aggregate\nbusiness metrics"]
    end

    style SILVER_RULE fill:#888,color:#fff
```

#### Gold: rules of the layer

```mermaid
flowchart LR
    subgraph GOLD_RULE["Gold rules"]
        direction TB
        R1["✅ Denormalization\n(wide tables for BI)"]
        R2["✅ Tables for specific\nuse cases\n(not 'all in one')"]
        R3["✅ Freshness SLA\n(e.g. updated by 06:00)"]
        R4["✅ Documentation\nfor every metric"]
        R5["❌ Do NOT keep\nraw records"]
        R6["❌ Do NOT mix\ngrain levels in one table"]
    end

    style GOLD_RULE fill:#b8860b,color:#fff
```

---

### Scalability: from 10 GB to 10 PB

```mermaid
graph TB
    subgraph SMALL["Small scale\n(up to ~100 GB)\nDuckDB alone"]
        SM1["DuckDB locally\nreads Parquet from S3"]
        SM2["One process,\none analyst"]
        SM3["Processing: minutes"]
    end

    subgraph MEDIUM["Medium scale\n(100 GB – 10 TB)\nDuckDB + orchestration"]
        ME1["dbt + DuckDB\nfor transformations"]
        ME2["Airflow / Prefect\nfor orchestration"]
        ME3["Hive partitioning\nis a must"]
        ME4["File size: 128–256 MB"]
    end

    subgraph LARGE["Large scale\n(10 TB – 1 PB)\nSpark / Iceberg"]
        LA1["Apache Spark\nfor ETL"]
        LA2["Apache Iceberg\n/ Delta Lake"]
        LA3["AWS Glue / Databricks"]
        LA4["DuckDB only\nfor analysts\n(Gold layer)"]
    end

    subgraph XLARGE["Very large\n(1 PB+)\ncustom architecture"]
        XL1["Distributed clusters"]
        XL2["Data Mesh\n(domain ownership)"]
        XL3["Separate catalogs\nper domain"]
    end

    SMALL --> MEDIUM --> LARGE --> XLARGE

    style SMALL fill:#2a9d8f,color:#fff
    style MEDIUM fill:#457b9d,color:#fff
    style LARGE fill:#264653,color:#fff
    style XLARGE fill:#1d3557,color:#fff
```

---

## 22. Limits and anti-patterns

### Critical limits of DuckDB

```mermaid
graph TD
    subgraph LIMITS["Limits of DuckDB"]
        L1["❌ Not for concurrent writes\n(one writer at a time)"]
        L2["❌ Not an OLTP replacement\n(no row UPDATE/INSERT\nat millions of transactions/sec)"]
        L3["❌ RAM limits for\nvery large JOINs\n(spills to disk, but slowly)"]
        L4["❌ No built-in\nTime Travel without Delta/Iceberg"]
        L5["❌ Single-node\n(no built-in\ndistributed execution)"]
    end

    subgraph SOLUTIONS["Solutions"]
        S1["→ Use append-only\nParquet or Delta Lake"]
        S2["→ Keep PostgreSQL\nfor OLTP"]
        S3["→ Partition properly\nto JOIN a smaller dataset"]
        S4["→ Delta Lake / Iceberg\non top of Parquet"]
        S5["→ For TB+ use\nSpark or MotherDuck"]
    end

    L1 --> S1
    L2 --> S2
    L3 --> S3
    L4 --> S4
    L5 --> S5

    style LIMITS fill:#e76f51,color:#fff
    style SOLUTIONS fill:#2a9d8f,color:#fff
```

---

### Partitioning anti-patterns

```mermaid
flowchart TD
    subgraph ANTI["❌ Anti-patterns"]
        A1["Over-partitioning\n(partitions by user_id,\nmillions of folders)"]
        A2["Wrong partition key\n(we filter by region,\nbut partition by source)"]
        A3["Small files\n(thousands of files of 1 KB\ninstead of dozens of 128 MB)"]
        A4["Mutable Parquet\n(rewriting files\ninstead of append)"]
        A5["No sorting\ninside the file\n(slow predicate pushdown\nat Row Group level)"]
    end

    subgraph FIX["✅ Solutions"]
        F1["Partition by date\nor category\n(< 10k folders)"]
        F2["Align the partition key\nwith the WHERE filters of queries"]
        F3["Compact files:\nCOPY ... TO with GROUP BY\nor use OPTIMIZE\nin Delta Lake"]
        F4["Append only:\nadd new files,\ndo not rewrite old ones"]
        F5["Sort data before writing:\nORDER BY date, region\nbefore COPY TO PARQUET"]
    end

    A1 --> F1
    A2 --> F2
    A3 --> F3
    A4 --> F4
    A5 --> F5

    style ANTI fill:#e76f51,color:#fff
    style FIX fill:#2a9d8f,color:#fff
```

---

### Recipe: compacting small files with DuckDB

After long streaming, thousands of tiny files often pile up. DuckDB lets you compact them without external tools:

```sql
-- Read all the small files of a month and write one large file
COPY (
    SELECT *
    FROM read_parquet(
        's3://lake/silver/events/year=2024/month=07/**/*.parquet',
        hive_partitioning = true
    )
    ORDER BY event_time, region   -- sorting for better predicate pushdown
)
TO 's3://lake/silver/events/year=2024/month=07/compacted.parquet'
(FORMAT PARQUET, CODEC 'ZSTD', ROW_GROUP_SIZE 131072);
-- ROW_GROUP_SIZE 131072 = 128K rows per Row Group
```

---

### Recipe: building the whole Silver layer from Bronze

```python
import duckdb

con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute("SET s3_region='eu-central-1';")

# Bronze → Silver: read, clean, write partitioned Parquet
con.execute("""
    COPY (
        SELECT
            order_id,
            CAST(customer_id AS VARCHAR)          AS customer_id,
            CAST(amount AS DOUBLE)                AS amount,
            CAST(order_date AS DATE)              AS order_date,
            LOWER(TRIM(region))                   AS region,
            YEAR(order_date)                      AS year,
            MONTH(order_date)                     AS month,
            DAY(order_date)                       AS day,
            NOW()                                 AS _processed_at
        FROM read_parquet(
            's3://lake/bronze/orders/**/*.parquet',
            hive_partitioning = true
        )
        WHERE order_id IS NOT NULL             -- basic validation
          AND amount > 0
        QUALIFY ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY _ingested_at DESC
        ) = 1                                  -- deduplication: keep the latest version
        ORDER BY order_date, region
    )
    TO 's3://lake/silver/orders/'
    (
        FORMAT PARQUET,
        CODEC 'SNAPPY',
        PARTITION BY (year, month, day),       -- Hive-style partitioning
        OVERWRITE_OR_IGNORE true
    )
""")
```

---

### Recipe: the Gold layer, aggregated analytics

```sql
-- Gold: a daily revenue table for the BI dashboard
COPY (
    SELECT
        year,
        month,
        region,
        COUNT(DISTINCT customer_id)  AS unique_customers,
        COUNT(*)                     AS total_orders,
        SUM(amount)                  AS revenue,
        AVG(amount)                  AS avg_order_value,
        PERCENTILE_CONT(0.5)
            WITHIN GROUP (ORDER BY amount) AS median_order_value
    FROM read_parquet(
        's3://lake/silver/orders/**/*.parquet',
        hive_partitioning = true
    )
    GROUP BY ALL
    ORDER BY year, month, region
)
TO 's3://lake/gold/revenue_by_region/'
(
    FORMAT PARQUET,
    CODEC 'ZSTD',           -- ZSTD is better for Gold: rarely read, maximum compression
    PARTITION_BY (year, month)
);
```

---

### Choosing a compression codec by layer

```mermaid
graph LR
    subgraph CODEC["Choosing the Parquet codec"]
        BRONZE_C["🥉 Bronze\nNo compression\nor Snappy\n(fast writes,\nwe reread often)"]
        SILVER_C["🥈 Silver\nSnappy\n(balance of speed\nand compression)"]
        GOLD_C["🥇 Gold\nZstd (level 3-9)\n(maximum compression,\nslow writes are\nfine for batch)"]
    end

    BRONZE_C --> SILVER_C --> GOLD_C

    style BRONZE_C fill:#cd7f32,color:#fff
    style SILVER_C fill:#888,color:#fff
    style GOLD_C fill:#b8860b,color:#fff
```

| Codec | Compression | Write speed | Read speed | When to use |
|---|---|---|---|---|
| **None** | — | Maximum | Maximum | Bronze (raw data, large files) |
| **Snappy** | Medium | High | High | Silver (operational data) |
| **Zstd** | Best | Medium | High | Gold (archive, we rarely write) |
| **Gzip** | Good | Slow | Medium | Compatibility with old systems |

---

## Summary

```mermaid
mindmap
  root((DuckDB))
    Architecture
      In-process / no server
      Column storage
      Vectorized execution
      Late materialization
    Parquet
      Row Groups
      Column Chunks
      Predicate Pushdown
      Column Pruning
      RLE + Snappy/Zstd
    Data Lake
      Schema-on-Read
      Medallion Architecture
      Bronze / Silver / Gold
      Data Swamp risk
    Data Lakehouse
      ACID + Object Storage
      Delta Lake / Iceberg
      Time Travel
      Open formats
    SQL
      read_parquet / read_csv_auto
      GROUP BY ALL
      ASOF JOIN
      Window Functions
      SUMMARIZE / DESCRIBE
    Integration
      pandas zero-copy
      Apache Arrow
      spatial extension
```

---

## What's next

The weekly report is ready. Two vans are waiting at the warehouse. The totals agree, but Taras is holding two slips for the same stop. [Check the load with Anna and Solomiia](05a_quality.ipynb), then [reproduce the morning report](05b_replay.ipynb). After that, return to bread prices and build [a dashboard for Marta Petrivna](dashboards/index.md).
