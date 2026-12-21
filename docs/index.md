# Data Science і візуалізація

**Від pandas до дашборда на Dash**

**Автор:** Viktor Nikoriak · **Видання:** 1.0 · **Python:** 3.12 · **Оновлено:** 18.12.2026

Відкрита книга українською про аналіз і візуалізацію даних на Python: шлях від таблиці в pandas через графіки Matplotlib, Seaborn і Plotly та SQL у DuckDB до власного інтерактивного дашборда на Dash —
на реальних відкритих датасетах про Україну (ціни на продукти, зарплати, курси валют, порти, клімат).

Кожен розділ — це ноутбук Jupyter: читай його тут або відкрий у Google Colab кнопкою
<img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"> на початку сторінки.
Перша клітинка ноутбука сама завантажує потрібні дані.

**Що потрібно знати заздалегідь:** Python на рівні книги [«Основи Python»](https://nikoriak.dev/python-fundamentals/) — списки й словники, функції та `lambda`, файли й CSV, модулі й `pip`. Pandas, графіки й SQL книга пояснює з нуля.

Після кожного розділу — [**Практика**](practice/index.md): 31 короткий ноутбук і 172 задачі з автоматичною перевіркою і розв'язками, по одному ноутбуку на тему.

## Історія, яка веде книгою

Книга — не набір прикладів, а історія. **Ліна** приходить аналітикинею в благодійний фонд «Хлібний кошик», який
розвозить продуктові набори по Україні. Керівниця фонду **Марта Петрівна** щодня вирішує, куди їде вантажівка, і
питає не «що в таблиці», а «куди везти і чому». Волонтер **Тарас** надсилає ціни з ринків — з пропусками, нулями й
дублікатами. Кожен розділ починається з нового питання до Ліни і закінчується відповіддю на нього.
Згодом у історії з'являються ще двоє: **Ірина**, координаторка організації-донора, яка фінансує закупівлі фонду
(розділи 2–4), і **Ігор**, технічний директор служби доставки «Смачно», що стає партнером фонду (розділ 5).

## Що всередині

Порядок — як у меню: кожна сторінка спирається на попередні, тому вперше краще читати підряд.

| Розділ | Про що |
|---|---|
| [1. pandas: основи](01_pandas_foundation.ipynb) | `DataFrame` і типи даних, завантаження CSV, `loc` і `query`, групування, дати, `merge` і `concat` |
| [2. Matplotlib](02_matplotlib.ipynb) | Figure і Axes, лінійні графіки, стовпчикові діаграми, гістограми, subplots, стилі |
| [3. Seaborn і Plotly](03_seaborn_plotly.ipynb) | boxplot, heatmap кореляцій, pairplot, інтерактивні графіки |
| [4. Реальні датасети](04_real_datasets.ipynb) | параметри `read_csv`, очищення брудних файлів, `groupby`/`transform`, `pivot`/`melt`, часові ряди, великі файли |
| [Аналіз даних з pandas](intro_pandas.md) | огляд розділів 1–4: від таблиці до висновку, і Dash-застосунок книги |
| [5. DuckDB і data lake](05_duckdb_data_lake.ipynb) | SQL поверх DataFrame і Parquet, озеро даних bronze → silver → gold |
| [DuckDB і data lake: огляд](intro_duckdb.md) і [довідник про Parquet і Data Lake](duckdb_parquet_datalake.md) | огляд розділу 5, патерни зберігання та аналізу |
| [Дашборди: Streamlit і Dash](dashboards/index.md) | два дашборди для Марти Петрівни крок за кроком: від порожньої папки до тестів і деплою |
| [Практика](practice/index.md) | короткі ноутбуки із задачами до розділів 1–5 |
| Довідник | аналіз даних, архітектура Dash, Streamlit |

Дані лежать у [`data/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/data),
код дашбордів — у [`projects/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects): `dash_api/` (дашборд історії книги), `streamlit_bread/` і `dash_bread/` (покрокові інструкції), `nyc_taxi_dashboard/` (озеро даних на DuckDB).

## З чого почати

Далі — [Розділ 1. Pandas: фундамент аналізу даних](01_pandas_foundation.ipynb): понеділок, Ліна щойно прийшла у фонд, і Марта Петрівна питає, чи подорожчав хліб.

## Знайшли помилку?

Відкрийте [issue на GitHub](https://github.com/NikoriakViktor/data-science-visualization/issues) або натисніть ✏️ угорі сторінки.

## Ліцензія і цитування

Текст — за ліцензією [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.uk): можна використовувати з посиланням на автора (Viktor Nikoriak) і книгу. Код — MIT.

```text
Nikoriak, V. (2026). Data Science і візуалізація: від pandas до дашборда на Dash. https://nikoriak.dev/data-science-visualization/
```
