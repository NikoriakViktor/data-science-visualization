# Data Science з pandas

**Автор:** Viktor Nikoriak · **Видання:** 1.0 · **Python:** 3.12 · **Оновлено:** 18.12.2026

Відкрита книга українською про аналіз даних на Python: pandas, візуалізація, DuckDB і дашборди —
на реальних відкритих датасетах про Україну (ціни на продукти, зарплати, курси валют, порти, клімат).

Кожен розділ — це ноутбук Jupyter: читай його тут або відкрий у Google Colab кнопкою
<img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"> на початку сторінки.
Перша клітинка ноутбука сама завантажує потрібні дані.

## Що всередині

| Розділ | Про що |
|---|---|
| [Аналіз даних з pandas](intro_pandas.md) | огляд частини: від таблиці до висновку |
| pandas: основи | `DataFrame` і типи даних, завантаження CSV, `loc` і `query`, групування, дати, `merge` і `concat` |
| Matplotlib | Figure і Axes, лінійні графіки, стовпчикові діаграми, гістограми, subplots, стилі |
| Seaborn і Plotly | boxplot, heatmap кореляцій, pairplot, інтерактивні графіки |
| Реальні датасети | параметри `read_csv`, очищення брудних файлів, `groupby`/`transform`, `pivot`/`melt`, часові ряди, великі файли |
| [DuckDB і data lake](intro_duckdb.md) | SQL поверх Parquet, патерни зберігання та аналізу |
| Довідник | аналіз даних, архітектура Dash, Streamlit |

Дані лежать у [`data/`](https://github.com/NikoriakViktor/data-science-pandas/tree/main/data),
код дашборда — у [`projects/nyc_taxi_dashboard/`](https://github.com/NikoriakViktor/data-science-pandas/tree/main/projects/nyc_taxi_dashboard).

## Знайшли помилку?

Відкрийте [issue на GitHub](https://github.com/NikoriakViktor/data-science-pandas/issues) або натисніть ✏️ угорі сторінки.

## Ліцензія

Текст — [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.uk), код — MIT.
Датасети в `data/` належать своїм джерелам і поширюються на їхніх умовах (див. `data/README.md`).
