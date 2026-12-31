# Data Science на Python українською: безкоштовна книга

**Коротко.** Це безкоштовна книга з аналізу даних на Python: Pandas, графіки Matplotlib, Seaborn і Plotly, SQL у DuckDB, дашборди на Streamlit і Dash. У книзі поєднано відкриті дані про Україну й навчальні приклади з вигаданими даними. Якщо основи Python уже знаєш, починай з розділу 1.

![Аналітика даних з Dash і pandas: діаграми, таблиця й дашборд](assets/img/data-analysis-dash-pandas.webp){ width="1536" height="840" style="height:auto;border-radius:12px" }

**Автор:** Viktor Nikoriak · **Видання:** 1.0 · **Python:** 3.12 · **Оновлено:** 30.12.2026

Відкрита книга українською про аналіз і візуалізацію даних на Python: шлях від таблиці в pandas через графіки Matplotlib, Seaborn і Plotly та SQL у DuckDB до власних інтерактивних дашбордів на Streamlit і Dash —
на реальних відкритих датасетах про Україну (ціни на продукти, зарплати, курси валют, порти, клімат).

Читай книгу на сайті. Щоб запустити код, відкрий навчальний ноутбук кнопкою **Open in Colab** на початку сторінки. Частину даних вбудовано в ноутбуки, решту завантажує код.

**Що потрібно знати заздалегідь:** Python на рівні книги [«Основи Python»](https://nikoriak.dev/python-fundamentals/) — списки й словники, функції та `lambda`, файли й CSV, модулі й `pip`. Pandas, графіки й SQL книга пояснює з нуля.

Окремо — [**Практика**](practice/index.md): 31 короткий ноутбук і 173 задачі з автоматичною перевіркою і розв'язками, по одному ноутбуку на тему.

## Історія, яка веде книгою

У [«Основах Python»](https://nikoriak.dev/python-fundamentals/) Максим учив Анну програмувати в кафе «Смачно». Тепер **Анна** працює аналітикинею даних у благодійному фонді «Хлібний кошик». **Максим** на фронті. Раніше вони могли цілий вечір сперечатися над одним рядком. Тепер іноді весь їхній день уміщається в кілька слів на екрані.

До Анни приходить **Соломія**, молода волонтерка, яка приймає дзвінки з громад. Вона хоче розібратися, як із цих розмов народжується рішення про доставку. Разом вони перевіряють, що означає один рядок, які ціни можна порівнювати і чого не видно на графіку.

**Марта Петрівна** керує фондом і вирішує, куди везти продуктові набори. **Тарас** водить машину фонду й збирає ціни на ринках. Щоб відповісти на запитання Марти Петрівни, часом доводиться знову телефонувати людям, які ці дані зібрали.

Згодом в історії з'являються ще двоє: **Уляна**, координаторка організації-донора, яка фінансує закупівлі фонду
(розділи 2–4), і **Ігор**, технічний директор служби доставки «Смачно» — тієї самої, яку починала писати Анна; тепер вона партнер фонду (розділ 5).

Коли дійдеш до [перевірки перед виїздом](05a_quality.ipynb), придивися, хто тепер ставить запитання. У [розмові про дашборд](dashboards/streamlit.md) Соломія вже чекає, поки Тарас сам помітить помилку. На [захисті](08a_defence.ipynb) Анні доведеться вирішити, чи втручатися, коли в кімнаті запанує тиша.

## Що всередині

Порядок — як у меню: кожна сторінка спирається на попередні, тому вперше краще читати підряд.

| Технологія | Теорія та навчальний маршрут | Практика і довідники |
|---|---|---|
| **Pandas** | [Series, DataFrame, CSV, фільтри, groupby](01_pandas_foundation.ipynb) | [7 практичних ноутбуків](practice/01_pandas/index.md) |
| **[Патерни аналізу](patterns/index.md)** | [Той самий місяць торік](patterns/01_same_month.ipynb) | Подорожчало чи просто сезон? Ціни на ринку й вантажі портів |
| | [Спільний старт](patterns/02_common_start.ipynb) | Що росте швидше, коли числа різного розміру? Збори фонду, ціни й урожай |
| | [Частка від цілого](patterns/03_share.ipynb) | Виросло саме чи разом з усім? Пожертви, порти й продукти, що подорожчали |
| | [Найбільші в кожній групі](patterns/04_top_in_group.ipynb) | Хто перший у кожному зборі, області й році, а не в усій таблиці |
| | [Ковзне середнє](patterns/05_moving_average.ipynb) | Що відбувається насправді, коли числа щодня скачуть. Пожертви, морква, порт |
| | [Накопичення](patterns/06_running_total.ipynb) | Скільки донорів дають половину грошей і чи збираємо більше, ніж торік |
| | [Рівні](patterns/07_levels.ipynb) | Кому дзвонити, а кому писати: де провести межу. Донори, хліб, порт |
| **Статистика** | [Кого описує середнє?](01a_statistics.ipynb) · [Вибірка і невизначеність](01b_sampling.ipynb) | Порівняння 21 ринку й вибірки з 12 домогосподарств |
| **Імовірність** | [Імовірність і розподіли](01c_probability.ipynb) · [Довірчі інтервали](01d_confidence.ipynb) | Усі 220 трійок домогосподарств · Перевірка покриття |
| **У пекарні** | [Центральна гранична теорема](01e_clt.ipynb) · [p-value](01f_p_value.ipynb) | Хто чекав чотири хвилини? · Чотири довгі очікування за десять відвідувань |
| **Два конверти** | [Помилки першого і другого роду](01g_errors.ipynb) | Хибна тривога · Пропущена зміна · Потужність тесту |
| **Дванадцять копійок** | [Статистична і практична значущість](01h_significance.ipynb) | Тест знаків · Розмір ефекту · Вартість доставки |
| **Звіт для правління** | [Кореляція і причинність](01i_causality.ipynb) · [Парадокс Сімпсона](01j_simpson.ipynb) | Чи допомогли набори? · Чому обидва диспетчери мають рацію? |
| **Два повідомлення** | [A/B-тестування](01k_ab_test.ipynb) · [Розмір вибірки й потужність](01l_power.ipynb) | П’ять дзвінків · Скільки родин запросити? |
| **Обіди для водіїв** | [Бутстреп](01m_bootstrap.ipynb) · [Вибір статистичного тесту](01n_tests.ipynb) | Дванадцять чеків · [Пам’ятка](reference/statistical_tests.md) |
| **Matplotlib** | [Figure, Axes, графіки та гістограми](02_matplotlib.ipynb) | [5 ноутбуків із візуалізації](practice/02_matplotlib/index.md) |
| **Перевірка графіка** | [Шкала, невизначеність і колір](02a_visual_checks.ipynb) | Обрізані стовпчики · Довірчий інтервал · Одноколірний друк |
| **Seaborn і Plotly** | [Розподіли, кореляції, інтерактивні графіки](03_seaborn_plotly.ipynb) | [5 практичних ноутбуків](practice/03_seaborn_plotly/index.md) |
| **Реальні датасети** | [Очищення, merge, pivot, часові ряди](04_real_datasets.ipynb) | [7 ноутбуків на українських даних](practice/04_real_datasets/index.md) |
| **Аналіз даних** | [Огляд розділів 1–4 та Dash-застосунок](intro_pandas.md) | [Патерни Data Analytics](reference/data_analytics.md) |
| **DuckDB і Data Lake** | [SQL, Parquet, bronze → silver → gold](05_duckdb_data_lake.ipynb) · [Огляд DuckDB](intro_duckdb.md) | [7 практичних ноутбуків](practice/05_duckdb/index.md) · [Довідник Parquet і Data Lake](duckdb_parquet_datalake.md) |
| **Перед виїздом** | [Якість даних](05a_quality.ipynb) · [Як відтворити звіт](05b_replay.ipynb) | [Пам’ятка диспетчера](reference/dispatch.md) |
| **Streamlit** | [Дашборд з нуля: фільтри, графіки, кеш, стан, деплой](dashboards/streamlit.md) | [Довідник Streamlit](reference/streamlit.md) · [Bistro Analytics крок за кроком](reference/streamlit_zero_to_hero.md) |
| **Dash** | [Дашборд з нуля: Plotly, layout, callbacks, тести](dashboards/dash.md) | [Архітектура Dash](reference/dash_architecture.md) · [Bistro Analytics на Dash](reference/dash_zero_to_hero.md) · [Порівняння Streamlit і Dash](dashboards/index.md) |
| **Перед правлінням** | [Етика даних](06_ethics.ipynb) · [Презентація результатів](07_briefing.ipynb) | [Один звіт для трьох аудиторій](reference/board_brief.md) |
| **Дипломний проєкт** | [Кому зателефонувати до дев’ятої?](08_capstone.ipynb) · [Захист Соломії](08a_defence.ipynb) | [Оцінювання зі 100 балів](reference/capstone.md) |
| **Епілог** | [Тільки довге, добре?](epilogue.md) | [Повернутися до першого рядка](01_pandas_foundation.ipynb) |

Хочеш повторити Python перед дашбордами? [Декоратори](https://nikoriak.dev/python-fundamentals/03_functions/05_decorators/) пояснюють синтаксис, на якому побудовано кешування Streamlit; [декоратори як архітектурний інструмент](https://nikoriak.dev/python-fundamentals/03_functions/06_decorators_architecture/) допоможуть зрозуміти реєстрацію callbacks.

Дані лежать у [`data/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/data),
код дашбордів — у [`projects/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects): `dash_api/` (дашборд історії книги), `dash_bread/` (покрокова інструкція), `nyc_taxi_dashboard/` (озеро даних на DuckDB). Дашборди на Streamlit — в окремих репозиторіях: [`streamlit-bread-dashboard`](https://github.com/NikoriakViktor/streamlit-bread-dashboard) і [`streamlit-restaurant-dashboard`](https://github.com/NikoriakViktor/streamlit-restaurant-dashboard).

## З чого почати

Далі — [Розділ 1. Pandas](01_pandas_foundation.ipynb): понеділок, Соломія сідає поруч з Анною, і Марта Петрівна питає, чи подорожчав хліб.

## Знайшли помилку?

Відкрийте [issue на GitHub](https://github.com/NikoriakViktor/data-science-visualization/issues) або натисніть ✏️ угорі сторінки.

## Ліцензія і цитування

Текст — за ліцензією [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.uk): можна використовувати з посиланням на автора (Viktor Nikoriak) і книгу. Код — MIT.

```text
Nikoriak, V. (2026). Data Science і візуалізація: від pandas до дашборда на Dash. https://nikoriak.dev/data-science-visualization/
```

