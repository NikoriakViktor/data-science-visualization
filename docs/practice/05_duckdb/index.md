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

## Чотири заявки з підсумку pandas

Соломія назвала Тарасові два номери. Анна попросила довести, що за цим самим правилом завтра він отримає інший список. Спробуй записати на папері номери на понеділок і вівторок. Яка заявка залишиться без підтвердження?

Запусти приклад у чистому ноутбуці з pandas і DuckDB. `FROM requests` бере таблицю з Python, `WHERE` відбирає заявки, `SELECT id` повертає їхні номери. Значення дня підставляємо замість `?` під час виконання.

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

— У середу ніхто не чекає? — запитав Тарас.

— У цих чотирьох рядках немає жодної заявки на середу. Я ще перевірю, чи надійшов журнал за цей день.

Зміни обидва фільтри для списку дзвінків. У SQL використай `NOT confirmed`, у pandas — `~requests["confirmed"]`. Заміни очікувані списки на `[43]`, `[]`, `[]`. Чому перевірка лише довжини списку могла б пропустити помилку?

## Далі

Зошити йдуть від простого до складного, тож почни з першого — [Перші запити в DuckDB](01_first_queries.ipynb). Після останнього — [Довідник](../../reference/dash_architecture.md).
