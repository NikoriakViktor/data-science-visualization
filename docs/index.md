# Data Science і візуалізація

**Від pandas до дашборда на Dash**

**Автор:** Viktor Nikoriak · **Видання:** 1.0 · **Python:** 3.12 · **Оновлено:** 18.12.2026

Відкрита книга українською про аналіз і візуалізацію даних на Python: шлях від таблиці в pandas через графіки Matplotlib, Seaborn і Plotly та SQL у DuckDB до власного інтерактивного дашборда на Dash —
на реальних відкритих датасетах про Україну (ціни на продукти, зарплати, курси валют, порти, клімат).

Кожен розділ — це ноутбук Jupyter: читай його тут або відкрий у Google Colab кнопкою
<img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"> на початку сторінки.
Перша клітинка ноутбука сама завантажує потрібні дані.

Після кожного розділу — [**Практика**](practice/index.md): 31 короткий ноутбук і 172 задачі з автоматичною перевіркою і розв'язками, по одному ноутбуку на тему.

## Історія, яка веде книгою

Книга — не набір прикладів, а історія. **Ліна** приходить аналітикинею в благодійний фонд «Хлібний кошик», який
розвозить продуктові набори по Україні. Керівниця фонду **Марта Петрівна** щодня вирішує, куди їде вантажівка, і
питає не «що в таблиці», а «куди везти і чому». Волонтер **Тарас** надсилає ціни з ринків — з пропусками, нулями й
дублікатами. Кожен розділ починається з нового питання до Ліни і закінчується відповіддю на нього.

## Що всередині

| Розділ | Про що |
|---|---|
| [Аналіз даних з pandas](intro_pandas.md) | огляд частини: від таблиці до висновку |
| pandas: основи | `DataFrame` і типи даних, завантаження CSV, `loc` і `query`, групування, дати, `merge` і `concat` |
| Matplotlib | Figure і Axes, лінійні графіки, стовпчикові діаграми, гістограми, subplots, стилі |
| Seaborn і Plotly | boxplot, heatmap кореляцій, pairplot, інтерактивні графіки |
| Реальні датасети | параметри `read_csv`, очищення брудних файлів, `groupby`/`transform`, `pivot`/`melt`, часові ряди, великі файли |
| [DuckDB і data lake](intro_duckdb.md) | SQL поверх Parquet, патерни зберігання та аналізу |
| [Дашборди: Streamlit і Dash](dashboards/index.md) | два дашборди для Марти Петрівни крок за кроком: від порожньої папки до тестів і деплою |
| Довідник | аналіз даних, архітектура Dash, Streamlit |

Дані лежать у [`data/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/data),
код дашбордів — у [`projects/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects): `dash_api/` (дашборд історії книги), `streamlit_bread/` і `dash_bread/` (покрокові інструкції), `nyc_taxi_dashboard/` (озеро даних на DuckDB).

## Знайшли помилку?

Відкрийте [issue на GitHub](https://github.com/NikoriakViktor/data-science-visualization/issues) або натисніть ✏️ угорі сторінки.

## Ліцензія і цитування

Текст — за ліцензією [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.uk): можна використовувати з посиланням на автора (Viktor Nikoriak) і книгу. Код — MIT.

```text
Nikoriak, V. (2026). Data Science і візуалізація: від pandas до дашборда на Dash. https://nikoriak.dev/data-science-visualization/
```
