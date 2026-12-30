# SQL вправи на DuckDB: 37 задач із розв'язками

**[Почни із сюжетної розминки](https://nikoriak.dev/data-science-visualization/practice/05_duckdb/03_window_functions/)** Марта Петрівна просить показати виторг після кожного рейсу. Анна повернула один підсумок. «Куди зник перший рейс?»

**Коротко.** Це 37 задач з аналітичного SQL. Сервер бази не потрібен: DuckDB працює прямо в ноутбуці. Перші чотири ноутбуки – про запити, останні три – про зберігання даних: Parquet, шари bronze, silver, gold і зіркову схему.

Короткі зошити до [розділу 5](../../05_duckdb_data_lake.ipynb): у кожному — нагадування на журналах «Смачно» і «Таксі» (той самий генератор із зерном 42, що й у розділі) і 5–6 завдань з автоматичною перевіркою та прихованим розв'язком. Кожен зошит працює окремо, зокрема в Colab; файли пише в тимчасову папку і в кінці видаляє.

- [Перші запити в DuckDB](01_first_queries.ipynb) — `duckdb.sql` над DataFrame, `.df()` і `.fetchall()`, `count(DISTINCT …)`, параметр `?`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/05_duckdb/01_first_queries.ipynb)
- [Агрегації: GROUP BY, HAVING, PIVOT](02_group_by.ipynb) — звіти по статусах, кухнях і районах, частка вихідних, `HAVING`, `PIVOT`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/05_duckdb/02_group_by.ipynb)
- [Віконні функції SQL](03_window_functions.ipynb) — накопичений виторг, `rank()` і `QUALIFY`, три найкращі кур'єри району, `lag`, ковзне середнє. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/05_duckdb/03_window_functions.ipynb)
- [pandas і DuckDB разом](04_pandas_duckdb.ipynb) — pandas-код → SQL і назад, `con.register`, Arrow-таблиця, `nlargest` над результатом запиту. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/05_duckdb/04_pandas_duckdb.ipynb)
- [Формати: CSV, Parquet і розбиття на папки](05_formats.ipynb) — розмір CSV і Parquet, читання двох стовпців, типи в CSV, групи рядків, Hive-розбиття. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/05_duckdb/05_formats.ipynb)
- [Озеро даних: bronze → silver](06_lake_layers.ipynb) — профіль сирих журналів, `TRY_CAST`, повтори, чисті й відкинуті рядки, ідемпотентний запис, маленька gold-вітрина. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/05_duckdb/06_lake_layers.ipynb)
- [Зіркова схема і gold-вітрини](07_star_schema.ipynb) — вимір дат, факти × виміри, вітрина у Parquet, звіт для Марти, `DELETE + INSERT` у транзакції. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/05_duckdb/07_star_schema.ipynb)

## Далі

Зошити йдуть від простого до складного, тож почни з першого — [Перші запити в DuckDB](01_first_queries.ipynb). Після останнього — [Довідник](../../reference/dash_architecture.md).
