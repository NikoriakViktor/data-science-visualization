---
name: data-science-teaching
description: Use when writing, editing or reviewing chapters of the book «Data Science і візуалізація» (notebooks in docs/, part intros, reference pages, projects/) — pandas, NumPy, matplotlib, seaborn, Plotly, DuckDB, Dash, Streamlit. Covers teaching method, chapter structure, Ukrainian style, notebook rules and checks. For library mechanics defer to pandas-pro, matplotlib, seaborn, dash-app-dev, developing-with-streamlit and the duckdb-skills plugin.
---

# Навчальна методика книги «Data Science і візуалізація»

Ця книга — самостійна відкрита книга Віктора Никоряка, **не курс**. Ніяких «урок N», модулів,
домашніх завдань, груп, дедлайнів чи викладача в тексті.

## Як пояснювати тему

Порядок усередині розділу завжди такий:

1. **Проблема з даних.** Одне конкретне питання до реального датасету з `data/`
   («Чи росла ціна хліба швидше за зарплату?»), а не абстрактне «розглянемо метод».
2. **Концепція.** Ментальна модель до синтаксису: `groupby` — це Split → Apply → Combine;
   `merge` — це SQL JOIN за ключем; Matplotlib — Figure (полотно) → Axes (область графіка) → Axis (вісь) → Artist (усе, що намальовано), тому з першого прикладу — `fig, ax = plt.subplots()`; `pivot`/`melt` — довгий і широкий формат; DuckDB — SQL-рушій у процесі Python.
3. **Механізм.** Що відбувається з даними: форма таблиці до і після, індекс, типи, копія чи вигляд.
   Для алгоритму (групування, злиття, resample, rolling) — покрокова Mermaid-діаграма на тих самих даних, що й код поруч.
4. **Мінімальний код** на справжніх даних, з виводом.
5. **Ускладнення** крок за кроком: ще один ключ, ще одна агрегація, пропуски, дати.
6. **Висновок з даних** одним реченням — що ми дізналися, а не що ми викликали.
7. **«Практика»** наприкінці розділу: 3–6 задач на іншому питанні до тих самих даних,
   заготовка `# TODO: твій код` і, де можливо, клітинка-перевірка з `assert`. Без розв'язків.

Наприкінці частини, де порівнюються підходи (Matplotlib / Seaborn / Plotly, pandas / DuckDB, Dash / Streamlit),
додавай таблицю або діаграму «як обрати».

## Мова і стиль

- Текст — українською, звертання на «ти». Код, ідентифікатори, назви колонок у коді, команди й шляхи — як є.
- Позиція автора замість «залежить від ситуації»: коли що обирати і чому.
- Не скорочуй наявний матеріал під час редагування: переписуй, зберігаючи пояснення, приклади, діаграми.
- Ніколи не вигадуй колонки, файли, значення чи висновки. Перевір датасет (`df.columns`, `df.dtypes`, `df.shape`), перш ніж писати про нього.

## Правила ноутбуків (`docs/*.ipynb`)

- Перша клітинка — бейдж «Open in Colab» на **власний** шлях ноутбука в `NikoriakViktor/data-science-visualization`.
- Друга — клітинка підготовки: бере `data/`, якщо поруч, інакше робить shallow/sparse clone репозиторію. Не ламай її.
- Дані читаються як `data/<файл>` з кореня репозиторію. Нових датасетів не додавай без згоди автора; джерела — в `data/README.md`.
- Редагуй ноутбуки через `json`/`nbformat`, зберігай виводи й метадані; `kernelspec` — `python3`.
- Посилання між розділами — відносні (`02_matplotlib.ipynb`, `reference/dash_architecture.md`); хук `tools/mkdocs_hooks/notebook_links.py` переписує їх для сайту.

## Версії бібліотек

- Приклади мають працювати і в pandas 2.2+, і в **pandas 3.x**, де Copy-on-Write увімкнено завжди
  (Colab і нові встановлення можуть мати різні версії): жодних ланцюжкових присвоєнь `df[a][b] = …`
  і `inplace=True` у нових прикладах — `df.loc[rows, col] = …` або method chaining з `assign`.
  Деталі: https://pandas.pydata.org/docs/user_guide/copy_on_write.html, зміни: https://pandas.pydata.org/docs/whatsnew/v3.0.0.html.
- Streamlit: не використовуй застарілий `use_container_width` (див. skill `developing-with-streamlit`).
- Перед твердженням про API перевір документацію тієї версії, що стоїть у `requirements.txt`.

## Mermaid

Лише п'ять класів (копіювати дослівно), без inline `style`, без `mindmap`, `<br>` замість `\n`, `так`/`ні`:

```text
classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px;
classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px;
classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px;
```

## Офіційні джерела (посилання в розділах — на них)

| Тема | Документація |
|---|---|
| pandas: старт | https://pandas.pydata.org/docs/getting_started/intro_tutorials/ |
| pandas: 10 хвилин | https://pandas.pydata.org/docs/user_guide/10min.html |
| pandas: user guide / API | https://pandas.pydata.org/docs/user_guide/ · https://pandas.pydata.org/docs/reference/ |
| groupby (Split-Apply-Combine) | https://pandas.pydata.org/docs/user_guide/groupby.html |
| NumPy для початківців | https://numpy.org/doc/stable/user/absolute_beginners.html |
| Matplotlib | https://matplotlib.org/stable/users/explain/quick_start.html |
| Seaborn | https://seaborn.pydata.org/tutorial.html |
| Plotly Express | https://plotly.com/python/plotly-express/ |
| Dash callbacks / тестування | https://dash.plotly.com/basic-callbacks · https://dash.plotly.com/testing |
| Streamlit caching | https://docs.streamlit.io/develop/concepts/architecture/caching |
| DuckDB + pandas | https://duckdb.org/docs/stable/guides/python/sql_on_pandas |

## Перевірка перед завершенням

```bash
python tools/gen_mkdocs.py .          # якщо додано або перейменовано сторінки
NO_MKDOCS_2_WARNING=1 mkdocs build    # без WARNING
```

Змінений застосунок Dash перевір через `dash_duo` (skill `dash-app-dev`), Streamlit — через `AppTest`
(skill `developing-with-streamlit`, `references/testing.md`). Не пиши, що код працює, якщо не запускав його.
