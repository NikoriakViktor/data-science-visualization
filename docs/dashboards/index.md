# Streamlit чи Dash: різниця і що обрати для дашборду

**Коротко.** Обирай Streamlit, якщо це твій перший дашборд або його треба показати швидко: він пишеться як звичайний скрипт. Обирай Dash, якщо фільтрів багато, вони залежать один від одного або обчислення важкі. Streamlit на кожну дію перезапускає весь скрипт, а Dash викликає лише потрібну функцію.

Що вже є: у п'яти розділах Анна знайшла відповіді в pandas і графіках, а в розділі 5 склала дані в озеро з gold-вітринами; готовий дашборд книги описано в розділі [«Dash-застосунок»](../intro_pandas.md#architecture). Тепер — як зібрати такий екран самому.

Ноутбуки — робочий стіл Анни. Марті Петрівні потрібен **один екран**: скільки коштує хліб, де він дорожчає найшвидше і чи можна цьому вірити. Ця частина книги — дві покрокові інструкції, як зібрати такий екран на Python. Від порожньої папки до застосунку в інтернеті, на тих самих даних, що й у розділах.

| Інструкція | Що будуємо | Кроків | Код |
|---|---|---|---|
| [Streamlit крок за кроком](streamlit.md) | «Хліб по областях»: фільтри, KPI, графіки Plotly, таблиця з CSV, три сторінки | 13 | [`streamlit-bread-dashboard`](https://github.com/NikoriakViktor/streamlit-bread-dashboard) |
| [Dash і Plotly крок за кроком](dash.md) | «Огляд» і «Ціни і курс»: callbacks, ланцюжок фільтрів, KPI, вкладки, дві сторінки | 12 | [`projects/dash_bread/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread) |

Кожен крок — окремий робочий файл: запусти його, подивись, що змінилось, потім читай пояснення. В обох інструкціях є тести (pytest) і деплой: Streamlit Community Cloud або Docker для Streamlit, gunicorn, Render або Docker для Dash.

Дашборди на Streamlit живуть в окремих репозиторіях: кожен можна клонувати, запустити або розмістити в хмарі без решти книги. Дашборди на Dash лежать у теці `projects/` репозиторію книги. Усі мають тести й `requirements.txt`.

У кожному розділі видно весь шлях: чиє питання, перша спроба й де вона зламалась, код, як він працює, чому зроблено саме так і яким інструментом.

| Дашборд | Для кого Анна його робить | Дані | Розділ | Код |
|---|---|---|---|---|
| **Хліб по областях** | Марта Петрівна, керівниця фонду: куди везти хліб першим | ціни WFP, 24 області | [Streamlit крок за кроком](streamlit.md) | [`streamlit-bread-dashboard`](https://github.com/NikoriakViktor/streamlit-bread-dashboard) |
| **Bistro Analytics** на Streamlit | Ірина, власниця кафе «Смачно»: скільки приносить субота | 244 чеки ресторану | [Streamlit від нуля](../reference/streamlit_zero_to_hero.md) | [`streamlit-restaurant-dashboard`](https://github.com/NikoriakViktor/streamlit-restaurant-dashboard) |
| **Bistro Analytics** на Dash | вона ж: натиснути на п'ятницю й побачити її чеки | ті самі 244 чеки | [Dash від нуля](../reference/dash_zero_to_hero.md) | [`projects/dash_bistro/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bistro) |
| **Хлібний кошик** | Марта Петрівна: ціна товару за роками і поруч із курсом долара | ціни WFP, курс FAO | [Dash крок за кроком](dash.md) | [`projects/dash_bread/`](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread) |

**Bistro Analytics зібрано двічі, на обох інструментах, з тим самим `pipeline.py`.** Пройди обидві історії поспіль, і різниця буде видна в коді, а не в описі.

## Чим вони відрізняються

Головна різниця — що відбувається, коли користувач змінює фільтр.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    subgraph ST ["Streamlit: скрипт перезапускається"]
        direction LR
        S1["користувач обрав<br>«Молоко»"] --> S2["увесь скрипт<br>згори донизу"]
        S2 --> S3["st.cache_data:<br>CSV не читається вдруге"]
        S3 --> S4["сторінка<br>намальована заново"]
    end
    subgraph DA ["Dash: викликається callback"]
        direction LR
        D1["користувач обрав<br>«Молоко»"] --> D2["лише callback,<br>де це Input"]
        D2 --> D3["повертає<br>нову фігуру"]
        D3 --> D4["оновлюється<br>лише dcc.Graph"]
    end
    ST ~~~ DA

    class S1,D1 step
    class S2,D2 warning
    class S3,D3 step
    class S4,D4 success
```

| | Streamlit | Dash |
|---|---|---|
| Як пишеться | звичайний скрипт згори донизу | layout з компонентів + callbacks |
| Що відбувається при дії | скрипт перезапускається повністю | викликається лише потрібний callback |
| Стан між діями | `st.session_state` | значення компонентів, `dcc.Store` |
| Контроль над інтерфейсом і поведінкою | менший | більший: кожен компонент і кожна залежність явні |
| Сервер | власний сервер Streamlit | Flask: `gunicorn app:server` |
| Безкоштовний хостинг з коробки | Streamlit Community Cloud | будь-який хостинг для Python-вебзастосунків |

## Як обрати

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px,color:#1a1a1a;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#1a1a1a;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1a1a1a;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px,color:#1a1a1a;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px,color:#1a1a1a;

    Q1{"треба показати аналіз<br>швидко, одній людині?"}
    Q2{"багато взаємопов'язаних<br>фільтрів і віджетів?"}
    Q3{"важкі обчислення<br>на кожну дію?"}
    ST["Streamlit"]
    DA["Dash"]
    Q1 -->|так| Q3
    Q1 -->|ні| Q2
    Q3 -->|ні| ST
    Q3 -->|так| DA
    Q2 -->|так| DA
    Q2 -->|ні| ST

    class Q1,Q2,Q3 decision
    class ST,DA success
```

Почни зі Streamlit, якщо ще не робив вебзастосунків: перший робочий екран буде за кілька кроків. Переходь на Dash, коли перезапуск усього скрипту стає повільним або потрібні складні залежності між елементами. Дашборд книги з вісьмома вкладками ([«Dash-застосунок»](../intro_pandas.md#architecture)) зроблено на Dash саме тому.

Довідники для глибини: [Streamlit: усі функції](../reference/streamlit.md), [Streamlit від нуля](../reference/streamlit_zero_to_hero.md), [Dash від нуля](../reference/dash_zero_to_hero.md), [Архітектура Dash](../reference/dash_architecture.md).

## Далі

Почни зі [Streamlit Python: дашборд з нуля за 13 кроків](streamlit.md): перший робочий екран з'явиться вже на першому кроці, а модель «скрипт перезапускається згори донизу» знадобиться, щоб потім оцінити, що змінює Dash.
