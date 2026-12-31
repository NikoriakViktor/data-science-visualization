# Задачі на аналіз реальних даних у Pandas з розв'язками

**[Почни із сюжетної розминки](https://nikoriak.dev/data-science-visualization/practice/04_real_datasets/01_read_formats/)** «Тарас знову надіслав один стовпець». Анна відкрила лист у звичайному редакторі. Соломія почервоніла й прибрала з чернетки слово «знову». Що розділяє поля?

**Коротко.** Це 42 задачі на справжніх файлах: зарплати Держстату, ціни на продукти, робота портів. Спершу файл треба правильно прочитати й очистити, і лише потім рахувати. Якщо Pandas ще новий для тебе, почни з його основ.

Короткі зошити до глави [«Розділ 4. Очищення реальних даних»](../../04_real_datasets.ipynb): у кожному — нагадування, приклад на справжніх даних і завдання з автоматичною перевіркою та прихованим розв'язком. Кожен зошит працює окремо, зокрема в Colab.

- [CSV з Excel: роздільники й кодування](01_read_formats.ipynb) — відкрити CSV з `;`, дробовою комою, датами `день.місяць.рік`, пробілом між тисячами; визначити кодування. <a href="https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/04_real_datasets/01_read_formats.ipynb" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>
- [Очищення даних: melt і типи](02_salary_cleaning.ipynb) — розібрати файл Держстату вручну: широка таблиця → `melt` → `to_numeric`, пропуски, Excel-версія. <a href="https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/04_real_datasets/02_salary_cleaning.ipynb" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>
- [Огляд таблиці й фільтри](03_explore_filters.ipynb) — огляд `info`/`value_counts`, маски, `isin`, `between`, `query` з `@`, `assign`. <a href="https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/04_real_datasets/03_explore_filters.ipynb" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>
- [Групування: agg, transform, rank](04_groupby.ipynb) — `agg` з іменами, `transform`, `rank`, групування за двома ключами. <a href="https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/04_real_datasets/04_groupby.ipynb" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>
- [merge: ключі й пастки](05_merge.ipynb) — `merge`, `how`, `indicator`, `validate`, «хліб на зарплату» по областях. <a href="https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/04_real_datasets/05_merge.ipynb" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>
- [pivot, pivot_table і melt](06_reshape.ipynb) — `pivot`, `pivot_table`, `melt` на даних Світового банку й WFP. <a href="https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/04_real_datasets/06_reshape.ipynb" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>
- [Часові пояси і великий CSV](07_ports_big_file.ipynb) — дати з поясом UTC, `sort_index` і зрізи, `resample`, `usecols`, `dtype`, `chunksize`. <a href="https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/04_real_datasets/07_ports_big_file.ipynb" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>

## Чи подешевшав цукор, якщо Україна піднялася в рейтингу?

Тарас поклав поруч дві записки Соломії. На січневій — четверте місце, на серпневій — друге.

— То в серпні за долар я купив би більше?

Перш ніж запускати код, запиши, що тобі треба знати для відповіді. Згадай, чому в таблиці `world` бракує дати. У ноутбуці розділу 4 після клітинки з `WORLD` прочитай файл ще раз. Додай дату й залиш тільки роздрібні ціни кілограма цукру.

```python
quotes = pd.read_csv(WORLD, usecols=[
    "date", "countryiso3", "commodity", "unit", "pricetype", "usdprice"
], parse_dates=["date"])
quotes = quotes.query("commodity == 'Sugar' and unit == 'KG' and pricetype == 'Retail'")
months = ["2026-01", "2026-08"]
prices = (quotes.assign(month=quotes["date"].dt.strftime("%Y-%m"))
          .pivot_table(index="countryiso3", columns="month",
                       values="usdprice", aggfunc="median")[months])
print(prices.count(), prices.loc["UKR"], prices.rank(method="min").loc["UKR"])
```

Тепер залиш тільки країни з ціною в обох місяцях. Спрогнозуй, чи зміниться місце України, якщо прибрати країни без серпневої ціни **до** обчислення січневого рейтингу. Перевір себе.

```python
paired = prices.dropna()
assert prices.count().tolist() == [37, 17]
assert prices.rank(method="min").loc["UKR"].tolist() == [4, 2]
assert len(paired) == 16
assert paired.rank(method="min").loc["UKR"].tolist() == [2, 2]
print((1 / paired.loc["UKR"]).round(2))
```

— Якщо рахувати за медіанною ціною, то в січні за долар виходило приблизно 1,52 кг, а в серпні — 1,47 кг, — відповіла Соломія. — А скільки ти купив би у своїй крамниці, я не знаю.

Тарас дістав із гаманця чек.

— А тепер?

Яких даних бракує, якщо чек лише за серпень? Чи гарантують ті самі 16 країн, що в обох місяцях ціни записували в тих самих крамницях?

## Далі

Зошити йдуть від простого до складного, тож почни з першого — [CSV з Excel: роздільники й кодування](01_read_formats.ipynb). Після останнього — [практика до розділу 5](../05_duckdb/index.md).
