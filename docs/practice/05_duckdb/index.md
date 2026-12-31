# SQL вправи на DuckDB: 37 задач із розв'язками

До вправ можна повернутися з уроків · [2. DuckDB у пам’яті й на диску](https://nikoriak.dev/data-science-visualization/05_duckdb_02_sql/) · [3. Віконні функції й листівки](https://nikoriak.dev/data-science-visualization/05_duckdb_03_windows/) · [4. Один звіт у pandas і DuckDB](https://nikoriak.dev/data-science-visualization/05_duckdb_04_pandas/) · [5. Що зберігають CSV, Parquet і JSON](https://nikoriak.dev/data-science-visualization/05_duckdb_05_formats/) · [7. Від bronze до silver і карантину](https://nikoriak.dev/data-science-visualization/05_duckdb_07_cleaning/) · [9. Зіркова схема та вітрини gold](https://nikoriak.dev/data-science-visualization/05_duckdb_09_star/)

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

## Замовлення № 417. Кур’єр натиснув двічі

У неділю ввечері замовлення № 416 уже доставили, № 417 ще чекало. У понеділок о 08:03 кур’єр натиснув «Доставлено» для № 417. Екран завис, і він натиснув ще раз о 08:04.

Перш ніж запускати код, запиши три відповіді. Скільки доставок бачить Марта на кінець неділі? Скільки бачить диспетчер зараз? Який час має залишитися в замовленні № 417?

Для досліду вистачить однієї бази DuckDB у пам’яті. Ми зберігаємо стан на межі тижнів в окремій таблиці. Умовне оновлення змінює тільки замовлення, яке ще чекає.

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

— Чому `count(*)` у неділю дає два? — запитала Анна.

— Бо замовлень уже було два. А час доставки стояв тільки в одному. Тому я рахую `count(delivered_at)`.

Прибери `AND delivered_at IS NULL` і запусти всю клітинку знову. Яка перевірка спрацює першою? Подивись, чи змінилася кількість доставок і чи зберігся час першого натискання. Поверни умову й перенеси той самий принцип на повторну видачу продуктового набору за однією заявкою.

## Де загубилися 610 гривень?

Для цієї вправи Ігор підтвердив, що кома в журналі каси розділяє гривні й копійки. У першій версії правила Соломія спробувала перетворити текст на число без заміни коми.

— Я вже виправила правило. Чому сума досі 412,50?

— А з якого файлу ти почала другий запуск?

Перш ніж виконувати код, знайди рядок, після якого в очищеній таблиці вже немає замовлення № 2. Спрогнозуй, чи допоможе зміна формату файлу повернути це замовлення.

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

— Я почала з таблиці, де другого чека вже не було. Коли повернулася до джерела, отримала 1 022,50 грн. А суму третього чека досі не знаю.

Обидва SQL-вирази задано в коді вправи. Не підставляй у них довільний текст користувача. Тепер зміни умову на `amount IS NULL` в окремому запиті й перевір, який номер треба повернути Ігореві для уточнення.

## Два однакові чеки чи одне замовлення двічі?

Тарас поклав перед Соломією два чеки по 200 грн. Номери різні. У файлі перший чек повторено, а в третього замість суми стоїть `n/a`.

— Запишу `sum(DISTINCT amount)`. Тоді двічі не додасться, — запропонувала Соломія.

— Котру з двох вечерь ти зараз викреслила? — Тарас присунув їй обидва чеки.

— Не знаю навіть котру. Суму я впізнала, а замовлення загубила. Звірю номери.

Перед запуском порахуй внесок вручну. Потім уяви, що партнер повернув перше замовлення. Обидві версії містять **повний день**. Всередині версії повтори точні. Різні записи з одним номером потребували б окремого правила.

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

У цьому прикладі кожен запуск перебудовує таблиці одного дня. Що станеться, якщо надійде тільки рядок про повернення? Перш ніж замінити день, віднови повну версію з попереднього журналу та погоджених виправлень.

## Далі

Зошити йдуть від простого до складного, тож почни з першого — [Перші запити в DuckDB](01_first_queries.ipynb). Після останнього — [Довідник](../../reference/dash_architecture.md).
