"""Generate mkdocs.yml (with nav from page titles) for a book. Usage: python tools/gen_mkdocs.py .  (run from the repo root after adding or renaming pages)"""
import json, re, sys
from pathlib import Path

root = Path(sys.argv[1]).resolve(); docs = root / "docs"
BOOKS = {
 "python-fundamentals": dict(
   name="Основи Python — Viktor Nikoriak",
   desc="Відкрита книга українською: Python від першої програми до ООП, алгоритмів і конкурентності. Інтерактивні схеми та ноутбуки Google Colab.",
   parts=[("Початок роботи", "01_start"), ("Основи мови", "02_basics"), ("Функції", "03_functions"),
          ("Програма: модулі, помилки, файли, тести", "04_program"), ("ООП і патерни", "05_oop"),
          ("Алгоритми та структури даних", "06_algorithms"), ("Конкурентність", "07_concurrency"),
          ("Інтерактивні схеми", "interactive"), ("Довідник", "reference")]),
 "data-science-visualization": dict(
   name="Data Science і візуалізація: від pandas до Dash — Viktor Nikoriak",
   desc="Безкоштовна книга українською: аналіз даних з Pandas, графіки Matplotlib, Seaborn і Plotly, SQL у DuckDB, дашборди Streamlit і Dash, практика в Colab.",
   en=dict(name="Data Science and Visualization: from pandas to Dash — Viktor Nikoriak",
           desc="A free book on data analysis with pandas, charts in Matplotlib, Seaborn and Plotly, SQL in DuckDB, Streamlit and Dash dashboards, with practice in Colab."),
   parts=None),
}
cfg = BOOKS[root.name]
SUB = {"projects": "Практичні завдання", "patterns": "Патерни (текстові версії схем)", "diagrams": "Діаграми",
       "python_core": "Python Core", "reference": "Довідник", "interactive": "Інтерактивні схеми",
       "practice": "Практика", "dashboards": "Дашборди: Streamlit і Dash", "01_pandas": "pandas: основи", "02_matplotlib": "Matplotlib",
       "03_seaborn_plotly": "Seaborn і Plotly", "04_real_datasets": "Реальні дані", "05_duckdb": "DuckDB і data lake"}

LABELS = {"Про книгу": "About the book", "Довідник": "Reference", "Практика": "Practice", "Дашборди: Streamlit і Dash": "Dashboards: Streamlit and Dash",
          "pandas: основи": "pandas basics", "Seaborn і Plotly": "Seaborn and Plotly", "Реальні дані": "Real data",
          "DuckDB і data lake": "DuckDB and the data lake"}   # menu label -> English; the titles of x.en.md / x.en.ipynb are added below

def title(p: Path) -> str:
    if p.suffix == ".ipynb":
        nb = json.loads(p.read_text(encoding="utf-8"))
        text = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "markdown")
    else:
        text = p.read_text(encoding="utf-8")
    m = re.search(r"^#\s+(.+)$", text, re.M)
    t = m.group(1) if m else p.stem.replace("_", " ")
    t = re.sub(r"[`*]", "", t)
    t = re.sub(r"^[^\wА-Яа-яІіЇїЄєҐґ(]+", "", t).strip()   # leading emoji
    return t.replace('"', "'")

# Menu labels (Ukrainian, English) of pages whose title is a search query. The text of the book says «розділ 1»,
# so the menu keeps the chapter numbers. A page without a label is named by its heading.
PANDAS = [
    "01_pandas_foundation.ipynb",
    "01_pandas_02_dataframe.ipynb",
    "01_pandas_03_index.ipynb",
    "01_pandas_04_csv.ipynb",
    "01_pandas_05_missing.ipynb",
    "01_pandas_06_filters.ipynb",
    "01_pandas_07_groupby.ipynb",
    "01_pandas_08_dates.ipynb",
    "01_pandas_09_merge.ipynb",
    "01_pandas_10_decision.ipynb",
    "01_pandas_11_memory.ipynb",
]
LABELS["Розділ 1. Pandas"] = "Chapter 1. pandas"
MATPLOTLIB = ["02_matplotlib.ipynb","02_matplotlib_02_line.ipynb","02_matplotlib_03_index.ipynb","02_matplotlib_04_markets.ipynb","02_matplotlib_05_basket.ipynb","02_matplotlib_06_hist.ipynb","02_matplotlib_07_bins.ipynb","02_matplotlib_08_subplots.ipynb","02_matplotlib_09_gridspec.ipynb","02_matplotlib_10_styles.ipynb"]
LABELS["Розділ 2. Matplotlib"] = "Chapter 2. Matplotlib"
DUCKDB = [
    "05_duckdb_data_lake.ipynb",
    "05_duckdb_02_sql.ipynb",
    "05_duckdb_03_windows.ipynb",
    "05_duckdb_04_pandas.ipynb",
    "05_duckdb_05_formats.ipynb",
    "05_duckdb_06_partitions.ipynb",
    "05_duckdb_07_cleaning.ipynb",
    "05_duckdb_08_reload.ipynb",
    "05_duckdb_09_star.ipynb",
    "05_duckdb_10_report.ipynb",
]
LABELS["Розділ 5. DuckDB і data lake"] = "Chapter 5. DuckDB and the Data Lake"
REAL_DATA = [
    "04_real_datasets.ipynb",
    "04_real_02_salary.ipynb",
    "04_real_03_prices.ipynb",
    "04_real_04_filters.ipynb",
    "04_real_05_groupby.ipynb",
    "04_real_06_merge.ipynb",
    "04_real_07_bread.ipynb",
    "04_real_08_pivot.ipynb",
    "04_real_09_ports.ipynb",
    "04_real_10_report.ipynb",
]
LABELS["Розділ 4. Очищення реальних даних"] = "Chapter 4. Cleaning Real Data"
SEABORN_PLOTLY = [
    "03_seaborn_plotly.ipynb",
    "03_seaborn_02_distributions.ipynb",
    "03_seaborn_03_heatmap.ipynb",
    "03_seaborn_04_pairplot.ipynb",
    "03_seaborn_05_trends.ipynb",
    "03_plotly_06_hover.ipynb",
    "03_plotly_07_world.ipynb",
]
LABELS["Розділ 3. Seaborn і Plotly"] = "Chapter 3. Seaborn and Plotly"
LABELS["Streamlit: дашборд за 13 кроків"] = "Streamlit: a Dashboard in 13 Steps"
LABELS["Dash і Plotly: дашборд за 12 кроків"] = "Dash and Plotly: a Dashboard in 12 Steps"
DASHBOARD_GROUPS = {
    "Streamlit: дашборд за 13 кроків": [
        "streamlit.md",
        "streamlit_02_rerun.md",
        "streamlit_03_cache.md",
        "streamlit_04_filters.md",
        "streamlit_05_kpi.md",
        "streamlit_06_charts.md",
        "streamlit_07_csv.md",
        "streamlit_08_layout.md",
        "streamlit_09_state.md",
        "streamlit_10_pages.md",
        "streamlit_11_theme.md",
        "streamlit_12_tests.md",
        "streamlit_13_deploy.md",
    ],
    "Dash і Plotly: дашборд за 12 кроків": [
        "dash.md",
        "dash_02_layout.md",
        "dash_03_data.md",
        "dash_04_graph.md",
        "dash_05_callback.md",
        "dash_06_state.md",
        "dash_07_chain.md",
        "dash_08_kpi.md",
        "dash_09_store.md",
        "dash_10_pages.md",
        "dash_11_tests.md",
        "dash_12_deploy.md",
    ],
}
STATISTICS = {
    "Статистика й невизначеність": ['01a_statistics.ipynb', '01a_markets.ipynb', '01b_sampling.ipynb', '01c_probability.ipynb', '01d_confidence.ipynb', '01e_clt.ipynb'],
    "Гіпотези та причинність": ['01f_p_value.ipynb', '01g_errors.ipynb', '01h_significance.ipynb', '01i_causality.ipynb', '01j_simpson.ipynb'],
    "A/B-тести й вибір методу": ['01k_ab_test.ipynb', '01l_power.ipynb', '01m_bootstrap.ipynb', '01n_tests.ipynb'],
}
LABELS["Статистика й невизначеність"] = "Statistics and uncertainty"
LABELS["Гіпотези та причинність"] = "Hypotheses and causality"
LABELS["A/B-тести й вибір методу"] = "A/B tests and method selection"
MENU = {
 "08b_budget": ("Захист кошторису. Одна копійка", "Defending a budget. One kopeck"),
 "07b_research": ("Як презентувати A/B-тест за хвилину", "How to present an A/B test in one minute"),
 "06b_export": ("Мінімізація даних і перевірка CSV", "Data minimisation and CSV checks"),
 "statistics_guide": ("Статистика в Python", "Statistics in Python"),
 "01a_statistics": ("Описова статистика", "Descriptive Statistics"),
 "01a_markets": ("Ціни на тих самих ринках", "Prices at the same markets"),
 "01b_sampling": ("Вибірка і невизначеність", "Sampling and Uncertainty"),
 "01c_probability": ("Імовірність і розподіли", "Probability and Distributions"),
 "01d_confidence": ("Довірчі інтервали", "Confidence Intervals"),
 "01e_clt": ("Центральна гранична теорема", "Central Limit Theorem"),
 "01f_p_value": ("p-value", "p-value"),
 "01g_errors": ("Помилки першого і другого роду", "Type I and Type II Errors"),
 "01h_significance": ("Статистична і практична значущість", "Statistical and Practical Significance"),
 "01i_causality": ("Кореляція і причинність", "Correlation and Causation"),
 "01j_simpson": ("Парадокс Сімпсона", "Simpson’s Paradox"),
 "01k_ab_test": ("A/B-тестування", "A/B Testing"),
 "01l_power": ("Розмір вибірки й потужність", "Sample Size and Power"),
 "01m_bootstrap": ("Бутстреп", "Bootstrap"),
 "01n_tests": ("Вибір статистичного тесту", "Choosing a Statistical Test"),

 "01_pandas_foundation": ("1. Series і записка Тараса", "1. Series and Taras’s note"),
 "01_pandas_02_dataframe": ("2. DataFrame і ціни на два товари", "2. A DataFrame for two products"),
 "01_pandas_03_index": ("3. Індекси й перші графіки", "3. Indexes and first charts"),
 "01_pandas_04_csv": ("4. CSV і значення одного рядка", "4. CSV and the meaning of a row"),
 "01_pandas_05_missing": ("5. Типи даних і пропуски", "5. Data types and missing values"),
 "01_pandas_06_filters": ("6. Фільтри loc і query", "6. Filtering with loc and query"),
 "01_pandas_07_groupby": ("7. Порівняння областей із groupby", "7. Comparing regions with groupby"),
 "01_pandas_08_dates": ("8. Дати й неповні періоди", "8. Dates and incomplete periods"),
 "01_pandas_09_merge": ("9. Ціни та курс із merge і concat", "9. Prices and exchange rates with merge and concat"),
 "01_pandas_10_decision": ("10. Висновок для Марти Петрівни", "10. A recommendation for Marta Petrivna"),
 "01_pandas_11_memory": ("11. Час і пам’ять великих таблиць", "11. Time and memory for large tables"),
 "02_matplotlib": ("1. Ціни WFP і середнє по Україні", "1. WFP prices and the national average"),
 "02_matplotlib_02_line": ("2. Лінійний графік ціни хліба", "2. A line chart of bread prices"),
 "02_matplotlib_03_index": ("3. Індекс цін зі спільною базою", "3. Price indices with a common baseline"),
 "02_matplotlib_04_markets": ("4. Горизонтальні стовпці й пропущені місяці", "4. Horizontal bars and missing months"),
 "02_matplotlib_05_basket": ("5. Згруповані й накопичені стовпці", "5. Grouped and stacked bars"),
 "02_matplotlib_06_hist": ("6. Гістограма й перевірка цін", "6. A histogram to check prices"),
 "02_matplotlib_07_bins": ("7. Ширина інтервалів і густина", "7. Bin width and density"),
 "02_matplotlib_08_subplots": ("8. Figure, Axes і чотири графіки", "8. Figure, Axes and four charts"),
 "02_matplotlib_09_gridspec": ("9. Спільна вісь часу й GridSpec", "9. A shared timeline and GridSpec"),
 "02_matplotlib_10_styles": ("10. Стилі, маркери й анотації", "10. Styles, markers and annotations"),
 "03_seaborn_plotly": ("1. Шкала й вибір графіка", "1. Scales and chart selection"),
 "03_seaborn_02_distributions": ("2. Boxplot і violinplot", "2. Boxplot and violinplot"),
 "03_seaborn_03_heatmap": ("3. Heatmap і кореляції", "3. Heatmaps and correlations"),
 "03_seaborn_04_pairplot": ("4. Pairplot і курс гривні", "4. Pairplot and the exchange rate"),
 "03_seaborn_05_trends": ("5. Календар і дві монети", "5. A calendar and two coins"),
 "03_plotly_06_hover": ("6. Інтерактивні графіки Plotly", "6. Interactive Plotly charts"),
 "03_plotly_07_world": ("7. Світові ціни й звіт для донорів", "7. Global prices and the donor report"),
 "04_real_datasets": ("1. CSV із десятковою комою", "1. CSV with decimal commas"),
 "04_real_02_salary": ("2. Зарплати, кодування й пропуски", "2. Wages, encoding and missing values"),
 "04_real_03_prices": ("3. Перевірка цін WFP", "3. Checking WFP prices"),
 "04_real_04_filters": ("4. Маски та query", "4. Masks and query"),
 "04_real_05_groupby": ("5. groupby, agg, transform і rank", "5. groupby, agg, transform and rank"),
 "04_real_06_merge": ("6. Пастки merge", "6. Common merge mistakes"),
 "04_real_07_bread": ("7. Хліб на зарплату", "7. How much bread can a wage buy?"),
 "04_real_08_pivot": ("8. pivot, pivot_table і melt", "8. pivot, pivot_table and melt"),
 "04_real_09_ports": ("9. Порти й часові ряди", "9. Ports and time series"),
 "04_real_10_report": ("10. Великий CSV і захист звіту", "10. Large CSV files and the donor report"),
 "intro_pandas": ("Аналіз даних з pandas: огляд розділів 1–4", "Data Analysis with pandas: Chapters 1–4 in One Page"),
 "05_duckdb_data_lake": ("1. Одне замовлення й цілий місяць", "1. One order and a whole month"),
 "05_duckdb_02_sql": ("2. DuckDB у пам’яті й на диску", "2. DuckDB in memory and on disk"),
 "05_duckdb_03_windows": ("3. Віконні функції й листівки", "3. Window functions and thank-you cards"),
 "05_duckdb_04_pandas": ("4. Один звіт у pandas і DuckDB", "4. One report in pandas and DuckDB"),
 "05_duckdb_05_formats": ("5. Що зберігають CSV, Parquet і JSON", "5. What CSV, Parquet and JSON preserve"),
 "05_duckdb_06_partitions": ("6. Озеро даних і розбиття на папки", "6. Data lakes and partitioning"),
 "05_duckdb_07_cleaning": ("7. Від bronze до silver і карантину", "7. From bronze to silver and quarantine"),
 "05_duckdb_08_reload": ("8. Повторне завантаження дня", "8. Loading the same day twice"),
 "05_duckdb_09_star": ("9. Зіркова схема та вітрини gold", "9. Star schema and gold data marts"),
 "05_duckdb_10_report": ("10. Понеділок о 8:47", "10. Monday at 8:47"),
 "intro_duckdb": ("OLTP, OLAP і data lake: огляд розділу 5", "OLTP, OLAP and the Data Lake: Chapter 5 in One Page"),
 "duckdb_parquet_datalake": ("Довідник Parquet і Data Lake", "Parquet and Data Lake Reference"),
 "dashboards/streamlit": ("1. Streamlit з нуля за 13 уроків. Перший запуск", "1. Streamlit in 13 lessons. Run your first app"),
 "dashboards/streamlit_02_rerun": ("2. Чому Streamlit перезапускає скрипт", "2. Why Streamlit reruns your script"),
 "dashboards/streamlit_03_cache": ("3. Як працює st.cache_data у Streamlit", "3. How st.cache_data works in Streamlit"),
 "dashboards/streamlit_04_filters": ("4. Фільтри Streamlit у бічній панелі", "4. Streamlit sidebar filters"),
 "dashboards/streamlit_05_kpi": ("5. Картки KPI та зміна ціни зі st.metric", "5. Streamlit KPI cards and price changes with st.metric"),
 "dashboards/streamlit_06_charts": ("6. Графіки Plotly у Streamlit", "6. Plotly charts in Streamlit"),
 "dashboards/streamlit_07_csv": ("7. Таблиця Streamlit і завантаження CSV", "7. Streamlit tables and CSV downloads"),
 "dashboards/streamlit_08_layout": ("8. Макет Streamlit із вкладками й колонками", "8. Streamlit layouts with tabs and columns"),
 "dashboards/streamlit_09_state": ("9. Скидання фільтрів через st.session_state", "9. Reset Streamlit filters with st.session_state"),
 "dashboards/streamlit_10_pages": ("10. Кілька сторінок у Streamlit", "10. Build a multipage Streamlit app"),
 "dashboards/streamlit_11_theme": ("11. Тема Streamlit у config.toml", "11. Set a Streamlit theme in config.toml"),
 "dashboards/streamlit_12_tests": ("12. Тестування Streamlit із pytest і AppTest", "12. Test Streamlit with pytest and AppTest"),
 "dashboards/streamlit_13_deploy": ("13. Публікація Streamlit у Community Cloud і Docker", "13. Deploy Streamlit with Community Cloud and Docker"),
 "dashboards/dash": ("1. Dash і Plotly з нуля за 12 уроків. Перший застосунок", "1. Dash and Plotly in 12 lessons. Your first app"),
 "dashboards/dash_02_layout": ("2. Dash layout і дерево компонентів", "2. Dash layout and the component tree"),
 "dashboards/dash_03_data": ("3. Як завантажувати дані CSV у Dash", "3. Loading CSV data in Dash"),
 "dashboards/dash_04_graph": ("4. Графік Plotly у Dash через dcc.Graph", "4. Display a Plotly figure in Dash with dcc.Graph"),
 "dashboards/dash_05_callback": ("5. Перший callback у Dash. Input та Output", "5. Your first Dash callback with Input and Output"),
 "dashboards/dash_06_state": ("6. Dash State і Input. Оновлення за кнопкою", "6. Dash State and Input. Update on a button click"),
 "dashboards/dash_07_chain": ("7. Ланцюжок callbacks і залежні фільтри Dash", "7. Chained callbacks and dependent filters in Dash"),
 "dashboards/dash_08_kpi": ("8. Картки KPI та CSS у Dash", "8. Dash KPI cards and CSS"),
 "dashboards/dash_09_store": ("9. Вкладки й спільні дані в dcc.Store", "9. Dash tabs and shared data with dcc.Store"),
 "dashboards/dash_10_pages": ("10. Dash Pages і карта України з Dash Leaflet", "10. Dash Pages and a map of Ukraine with Dash Leaflet"),
 "dashboards/dash_11_tests": ("11. Тести Dash для даних, callbacks та інтерфейсу", "11. Testing Dash data, callbacks and the interface"),
 "dashboards/dash_12_deploy": ("12. Публікація Dash на Render і запуск у Docker", "12. Deploy Dash on Render and run it in Docker"),
 "reference/dash_architecture": ("Архітектура Dash", "Dash Architecture"),
 "reference/data_analytics": ("Основи аналітики даних", "Data Analytics Basics"),
 "reference/streamlit": ("Довідник Streamlit", "Streamlit Reference"),
 "reference/streamlit_zero_to_hero": ("Streamlit від нуля: дашборд ресторану", "Streamlit from Zero: a Restaurant Dashboard"),
 "reference/dash_zero_to_hero": ("Dash від нуля: клік по графіку", "Dash from Zero: Clickable Charts"),
 "practice/01_pandas/01_series_dataframe": ("Series і DataFrame", "Series and DataFrame"),
 "practice/01_pandas/02_read_csv_first_look": ("read_csv і перший погляд", "read_csv and a first look"),
 "practice/01_pandas/03_dtypes_memory": ("Типи даних і пам'ять", "Data types and memory"),
 "practice/01_pandas/04_filtering": ("Фільтрація: loc, query і булеві маски", "Filtering: loc, query and boolean masks"),
 "practice/01_pandas/05_groupby": ("groupby і агрегації", "groupby and aggregations"),
 "practice/01_pandas/06_dates": ("Дати: .dt і resample", "Dates: .dt and resample"),
 "practice/01_pandas/07_merge_concat": ("merge і concat", "merge and concat"),
 "practice/02_matplotlib/01_line_plot": ("Лінійний графік", "Line plot"),
 "practice/02_matplotlib/02_bar_chart": ("Стовпчаста діаграма", "Bar chart"),
 "practice/02_matplotlib/03_histogram": ("Гістограма", "Histogram"),
 "practice/02_matplotlib/04_subplots": ("Figure, Axes і subplots", "Figure, Axes and subplots"),
 "practice/02_matplotlib/05_styles_annotate_save": ("Кольори, стилі, анотації й збереження", "Colors, styles, annotations and saving"),
 "practice/03_seaborn_plotly/01_distributions": ("Розподіли: boxplot, violinplot, histplot", "Distributions: boxplot, violinplot, histplot"),
 "practice/03_seaborn_plotly/02_heatmaps": ("Кореляції і heatmap", "Correlations and heatmap"),
 "practice/03_seaborn_plotly/03_pairplot": ("Pairplot", "Pairplot"),
 "practice/03_seaborn_plotly/04_plotly_express": ("Інтерактивні графіки в Plotly Express", "Interactive charts in Plotly Express"),
 "practice/03_seaborn_plotly/05_plotly_layout": ("Налаштування Plotly: hover, facet, layout", "Plotly settings: hover, facet, layout"),
 "practice/04_real_datasets/01_read_formats": ("CSV з Excel: роздільники й кодування", "CSV from Excel: separators and encoding"),
 "practice/04_real_datasets/02_salary_cleaning": ("Очищення даних: melt і типи", "Data cleaning: melt and types"),
 "practice/04_real_datasets/03_explore_filters": ("Огляд таблиці й фільтри", "Looking at a table and filtering"),
 "practice/04_real_datasets/04_groupby": ("Групування: agg, transform, rank", "Grouping: agg, transform, rank"),
 "practice/04_real_datasets/05_merge": ("merge: ключі й пастки", "merge: keys and traps"),
 "practice/04_real_datasets/06_reshape": ("pivot, pivot_table і melt", "pivot, pivot_table and melt"),
 "practice/04_real_datasets/07_ports_big_file": ("Часові пояси і великий CSV", "Time zones and a large CSV"),
 "practice/05_duckdb/01_first_queries": ("Перші запити в DuckDB", "First queries in DuckDB"),
 "practice/05_duckdb/02_group_by": ("Агрегації: GROUP BY, HAVING, PIVOT", "Aggregations: GROUP BY, HAVING, PIVOT"),
 "practice/05_duckdb/03_window_functions": ("Віконні функції SQL", "SQL window functions"),
 "practice/05_duckdb/04_pandas_duckdb": ("pandas і DuckDB разом", "pandas and DuckDB together"),
 "practice/05_duckdb/05_formats": ("Формати: CSV, Parquet і розбиття на папки", "Formats: CSV, Parquet and splitting into folders"),
 "practice/05_duckdb/06_lake_layers": ("Озеро даних: bronze → silver", "The data lake: bronze → silver"),
 "practice/05_duckdb/07_star_schema": ("Зіркова схема і gold-вітрини", "Star schema and gold data marts"),
}

def label(p: Path) -> str:
    key = p.relative_to(docs).as_posix().rsplit(".", 1)[0]
    names = MENU.get(key.removesuffix(".en"))
    return names[key.endswith(".en")] if names else title(p)

def entries(folder: Path, indent: int):
    out = []; pad = " " * indent
    idx = folder / "index.md"
    if idx.exists() and folder != docs: out.append(f'{pad}- {folder.relative_to(docs).as_posix()}/index.md')  # the root index is «Про книгу» already
    ORDER = {"01_start": ["python_mental_model.md", "zen_of_python.md", "colab.md", "jupyter.md", "environment_setup.md",
                          "pycharm.md", "vscode.md", "01_first_program.ipynb", "troubleshooting.md"],
             "dashboards": [name for group in DASHBOARD_GROUPS.values() for name in group],
             # «Dash від нуля» builds on the Streamlit version, so it goes after it
             "reference": ["dash_architecture.md", "data_analytics.md", "streamlit.md", "streamlit_zero_to_hero.md", "dash_zero_to_hero.md"],
             # DS book root: the pandas overview closes chapters 1–4, the DuckDB overview and reference follow chapter 5
             "docs": [*PANDAS, "statistics_guide.md", *(name for files in STATISTICS.values() for name in files), *MATPLOTLIB, *SEABORN_PLOTLY, *REAL_DATA,
                      "intro_pandas.md", *DUCKDB, "intro_duckdb.md", "duckdb_parquet_datalake.md"]}
    order = ORDER.get(folder.name, [])
    key = lambda p: (order.index(p.name) if p.name in order else len(order), p.name)
    for p in sorted(folder.iterdir(), key=key):
        if p.is_file() and p.suffix in (".md", ".ipynb") and p.name != "index.md" and ".en." not in p.name:
            en = p.with_name(f"{p.stem}.en{p.suffix}")
            if en.exists(): LABELS[label(p)] = label(en)
            group = next((title for title, files in DASHBOARD_GROUPS.items()
                          if folder == docs / "dashboards" and p.name in files), None)
            if group:
                if p.name == DASHBOARD_GROUPS[group][0]:
                    out.append(f'{pad}- "{group}":')
                out.append(f'{pad}  - "{label(p)}": dashboards/{p.name}')
            elif folder == docs and p.name in PANDAS:
                if p.name == PANDAS[0]:
                    out.append(f'{pad}- "Розділ 1. Pandas":')
                out.append(f'{pad}  - "{label(p)}": {p.name}')
            elif folder == docs and any(p.name in files for files in STATISTICS.values()):
                section = next(k for k, files in STATISTICS.items() if p.name in files)
                if p.name == STATISTICS[section][0]:
                    out.append(f'{pad}- "{section}":')
                out.append(f'{pad}  - "{label(p)}": {p.name}')
            elif folder == docs and p.name in MATPLOTLIB:
                if p.name == MATPLOTLIB[0]:
                    out.append(f'{pad}- "Розділ 2. Matplotlib":')
                out.append(f'{pad}  - "{label(p)}": {p.name}')
            elif folder == docs and p.name in SEABORN_PLOTLY:
                if p.name == SEABORN_PLOTLY[0]:
                    out.append(f'{pad}- "Розділ 3. Seaborn і Plotly":')
                out.append(f'{pad}  - "{label(p)}": {p.name}')
            elif folder == docs and p.name in DUCKDB:
                if p.name == DUCKDB[0]:
                    out.append(f'{pad}- "Розділ 5. DuckDB і data lake":')
                out.append(f'{pad}  - "{label(p)}": {p.name}')
            elif folder == docs and p.name in REAL_DATA:
                if p.name == REAL_DATA[0]:
                    out.append(f'{pad}- "Розділ 4. Очищення реальних даних":')
                out.append(f'{pad}  - "{label(p)}": {p.name}')
            else:
                out.append(f'{pad}- "{label(p)}": {p.relative_to(docs).as_posix()}')
    for p in sorted(folder.iterdir()):
        if p.is_dir() and any(q.suffix in (".md", ".ipynb") for q in p.rglob("*")) and p.name not in ("img", "stylesheets", "javascripts", "classes"):
            out.append(f'{pad}- "{SUB.get(p.name, p.name)}":'); out += entries(p, indent + 2)
    return out

nav = ["nav:", "  - Про книгу: index.md"]   # the way back to nikoriak.dev is the menu bar in overrides/main.html
if cfg["parts"]:
    for label, d in cfg["parts"]:
        nav.append(f'  - "{label}":'); nav += entries(docs / d, 4)
else:
    nav += [l for l in entries(docs, 2) if not l.strip().startswith("- index.md")]
repo = root.name

def i18n(cfg) -> str:
    """English edition: x.en.md / x.en.ipynb beside the original. tools/build_site.py reads this block."""
    en = cfg.get("en")
    if not en: return ""
    labels = "".join(f'            {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}\n' for k, v in LABELS.items())
    return f"""  - i18n:
      docs_structure: suffix
      fallback_to_default: true
      languages:
        - locale: uk
          default: true
          name: Українська
          build: true
        - locale: en
          name: English
          build: true
          site_name: {json.dumps(en["name"], ensure_ascii=False)}
          site_description: {json.dumps(en["desc"])}
          copyright: '© 2026 Viktor Nikoriak · text — <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, code — MIT'
          nav_translations:
{labels}"""

yml = f"""site_name: "{cfg['name']}"
site_description: "{cfg['desc']}"
site_author: Viktor Nikoriak
site_url: https://nikoriak.dev/{repo}/
repo_url: https://github.com/NikoriakViktor/{repo}
repo_name: NikoriakViktor/{repo}
edit_uri: edit/main/docs/
copyright: '© 2026 Viktor Nikoriak · текст — <a href="https://creativecommons.org/licenses/by/4.0/deed.uk">CC BY 4.0</a>, код — MIT'
docs_dir: docs

theme:
  name: material
  custom_dir: overrides
  language: uk
  features:
    - navigation.tabs
    - navigation.sections
    - navigation.indexes
    - navigation.path
    - navigation.prune
    - navigation.footer
    - navigation.top
    - toc.follow
    - search.highlight
    - search.suggest
    - content.code.copy
    - content.action.edit
  palette:
    - media: "(prefers-color-scheme: light)"
      scheme: default
      primary: indigo
      accent: indigo
      toggle:
        icon: material/weather-night
        name: Темна тема
    - media: "(prefers-color-scheme: dark)"
      scheme: slate
      primary: indigo
      accent: indigo
      toggle:
        icon: material/weather-sunny
        name: Світла тема

markdown_extensions:
  - pymdownx.superfences:
      custom_fences:
        - name: mermaid
          class: mermaid
          format: !!python/name:pymdownx.superfences.fence_code_format
  - pymdownx.highlight:
      anchor_linenums: true
  - pymdownx.inlinehilite
  - admonition
  - pymdownx.details
  - pymdownx.tabbed:
      alternate_style: true
  - attr_list
  - md_in_html
  - tables
  - toc:
      permalink: true
      # keep Cyrillic in heading ids («## 0. Що таке патерн» → #0-що-таке-патерн), as the book's links expect;
      # the default slugify drops non-ASCII letters (→ #0, #_1)
      slugify: !!python/object/apply:pymdownx.slugs.slugify
        kwds:
          case: lower

extra_css:
  - stylesheets/extra.css
  - stylesheets/notebooks.css
  - stylesheets/share.css
extra_javascript:
  - javascripts/sidebars.js
  - javascripts/share.js

# Two builders read this file. Zensical (main) ignores `hooks:` and the search options below:
# after `zensical build` run tools/postbuild_links.py (it does notebook_links.py's job).
# MkDocs (fallback, requirements-mkdocs.txt) runs the hooks; postbuild_links.py then changes nothing.
hooks:
  - tools/mkdocs_hooks/uk_search.py
  - tools/mkdocs_hooks/notebook_links.py

plugins:
  - search:
      lang: en
      pipeline: [stemmer, stopWordFilter, trimmer]
  - mkdocs-jupyter:
      include: ["*.ipynb"]
      include_source: true
      execute: false
      include_requirejs: true
{i18n(cfg)}
extra:
  homepage: https://nikoriak.dev/
  telegram:           # the buttons under every page (overrides/partials/reader_feedback.html); an empty value hides its button
    channel: https://t.me/nikoriak_dev
    group: https://t.me/nikoriak_dev_chat
    author: https://t.me/nikoriak_dev?direct    # messages to the channel; when empty, the button opens the contact page
  social:
    - icon: fontawesome/brands/github
      link: https://github.com/NikoriakViktor

validation:
  nav:
    omitted_files: warn
  links:
    not_found: warn

"""
(root / "mkdocs.yml").write_text(yml + "\n".join(nav) + "\n", encoding="utf-8")
print("\n".join(nav))

