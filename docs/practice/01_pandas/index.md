# Pandas практика: 41 задача з розв'язками і перевіркою

**[Почни із сюжетної розминки](https://nikoriak.dev/data-science-visualization/practice/01_pandas/01_series_dataframe/)** «Перший рядок — Львів». Тарас переставив міста, і Соломія мало не надіслала чужу ціну. Анна запитала, що переживе зміну порядку.

**Історія в коді.** [Соломія звіряє ринки за два місяці](07_merge_concat.ipynb). Середня ціна хліба зросла, хоча на обох спільних ринках вона не змінилася. Що помітила Соломія у повідомленні Тараса?

**Коротко.** Це 41 задача з Pandas у семи ноутбуках: від створення DataFrame до з'єднання таблиць. Кожна перевіряє себе сама й має розв'язок. Проходь їх по порядку: фільтри потрібні для `groupby`, а `groupby` для дат.

Короткі зошити до [розділу 1](../../01_pandas_foundation.ipynb): у кожному — нагадування, приклад на даних WFP, графік з одним питанням і 5–6 завдань з автоматичною перевіркою та прихованим розв'язком. Відкривай у Colab або локально.

## Коли переходити до вправ

До практики можна повертатися після кожного уроку. Третій зошит про пам’ять зручно залишити насамкінець.

Зошит 1 — [1. Series і записка Тараса](../../01_pandas_foundation.ipynb) · [2. DataFrame і ціни на два товари](../../01_pandas_02_dataframe.ipynb) · [3. Індекси й перші графіки](../../01_pandas_03_index.ipynb)

Зошит 2 — [4. CSV і значення одного рядка](../../01_pandas_04_csv.ipynb) · [5. Типи даних і пропуски](../../01_pandas_05_missing.ipynb)

Зошит 3 — [11. Час і пам’ять великих таблиць](../../01_pandas_11_memory.ipynb)

Зошит 4 — [6. Фільтри loc і query](../../01_pandas_06_filters.ipynb)

Зошит 5 — [7. Порівняння областей із groupby](../../01_pandas_07_groupby.ipynb)

Зошит 6 — [8. Дати й неповні періоди](../../01_pandas_08_dates.ipynb)

Зошит 7 — [9. Ціни та курс із merge і concat](../../01_pandas_09_merge.ipynb) · [10. Висновок для Марти Петрівни](../../01_pandas_10_decision.ipynb)

## Відкрити зошит

- [Series і DataFrame](01_series_dataframe.ipynb) — створення Series і DataFrame, `[]` vs `.loc`, вирівнювання за мітками. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/01_pandas/01_series_dataframe.ipynb)
- [read_csv і перший погляд](02_read_csv_first_look.ipynb) — `usecols`, `parse_dates`, `nrows`, `info`, `describe`, `value_counts`, `isna`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/01_pandas/02_read_csv_first_look.ipynb)
- [Типи даних і пам'ять](03_dtypes_memory.ipynb) — `memory_usage(deep=True)`, `category`, `float32`, downcasting. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/01_pandas/03_dtypes_memory.ipynb)
- [Фільтрація: loc, query і булеві маски](04_filtering.ipynb) — маски з `&`/`~`, `.loc[рядки, стовпці]`, `.isin`, `.query`, зміна даних через `.loc`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/01_pandas/04_filtering.ipynb)
- [groupby і агрегації](05_groupby.ipynb) — `size`, `mean`, іменовані `agg`, `filter`, `transform`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/01_pandas/05_groupby.ipynb)
- [Дати: .dt і resample](06_dates.ipynb) — `.dt`, `resample`, `pct_change`, дублікати дат. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/01_pandas/06_dates.ipynb)
- [merge і concat](07_merge_concat.ipynb) — `merge` (inner/left/outer), ціна в доларах, `concat`, кореляція по продуктах. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/01_pandas/07_merge_concat.ipynb)

## Далі

Зошити йдуть від простого до складного, тож почни з першого — [Series і DataFrame](01_series_dataframe.ipynb). Після останнього — [практика до розділу 2](../02_matplotlib/index.md).
