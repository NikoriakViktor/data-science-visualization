# Кілька сторінок у Streamlit

Урок 10/13 · [Підготовка](streamlit.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

У папці проєкту виконай `streamlit run streamlit_app.py`.

## Крок 10. Кілька сторінок { #step-10 }

— Скопіюю меню на кожну сторінку. Тоді воно буде однакове.

Анна закреслила один рік у першій копії.

— А тепер?

— На одній сторінці в мене вже інший період. І щоразу доведеться згадувати, де ще я його міняла.

Анна поклала поряд два аркуші й одну лінійку.

— Як показати той самий відрізок на обох?

— Прикласти одну лінійку. Зроблю один вибір років перед відкриттям будь-якої сторінки. Кожна отримає ті самі межі.

— Це **спільний стан сторінок**.

Соломія одразу винесла до спільного меню ще й товар. Для перевірки вибрала олію та перейшла до таблиці.

Анна переглядає `step_09_state.py` і питає себе: «Що тут потрібне всім вкладкам, а що — лише одній?» Фільтри й дані потрібні всім, графіки — кожен своїй вкладці. Це і є межа, по якій файл ріжеться на сторінки.

Вкладки в одному файлі вже тісні: `step_09_state.py` розрісся до 104 рядків. Фінальний застосунок розкладаємо на сторінки: `streamlit_app.py` — вхідна точка з фільтрами й меню, кожна сторінка — окремий файл в `app_pages/`. Спільне (кеш, фільтри, поточний вибір) — в модулі `app_data.py`, бо сторінки виконуються у власному просторі імен і не бачать функцій зі `streamlit_app.py`.

```python
# app_data.py
"""Спільне для всіх сторінок: кешовані дані, фільтри за замовчуванням, поточний вибір.

Сторінки з app_pages/ виконуються у власному просторі імен і не бачать функцій
зі streamlit_app.py, тому все спільне живе тут.
"""

import streamlit as st

from bread_data import change_by_oblast, filter_prices, read_prices, unit_of

DEFAULTS = {"commodity": "Bread (first grade flour)", "oblasts": [], "years": (2021, 2025)}


@st.cache_data(show_spinner="Читаю ціни WFP…")
def load_prices():
    return read_prices()


def init_filters():
    """Записує значення за замовчуванням у session_state один раз за сесію."""
    for name, value in DEFAULTS.items():
        st.session_state.setdefault(name, value)


def reset_filters():
    """Колбек кнопки: виконується ДО перезапуску, тож віджети ще не створені."""
    for name, value in DEFAULTS.items():
        st.session_state[name] = value


def current_selection() -> dict:
    """Дані під поточні фільтри з session_state; зупиняє сторінку, якщо порівнювати нема з чим."""
    prices = load_prices()
    commodity = st.session_state["commodity"]
    years = st.session_state["years"]
    filtered = filter_prices(prices, commodity, st.session_state["oblasts"], years)
    table = change_by_oblast(filtered, years)
    if table.empty:
        st.warning("Оберіть період щонайменше з двох років і області, де є ціни за обидва роки.",
                   title="Нема з чим порівняти")
        st.stop()
    return {"commodity": commodity, "years": years, "filtered": filtered, "table": table,
            "unit": unit_of(prices, commodity)}
```

Вхідна точка — фільтри в бічній панелі (вони однакові на всіх сторінках) і меню вгорі:

```python
# streamlit_app.py — фінальний застосунок: фільтри для всіх сторінок + навігація
import streamlit as st

from app_data import init_filters, load_prices, reset_filters
from bread_data import COMMODITY_UA

st.set_page_config(page_title="Хліб по областях", page_icon=":material/bakery_dining:",
                   layout="wide")

init_filters()
prices = load_prices()

with st.sidebar:
    st.header("Фільтри")
    st.selectbox("Товар", list(COMMODITY_UA), format_func=COMMODITY_UA.get, key="commodity")
    st.multiselect("Області", sorted(prices["oblast"].unique()), placeholder="усі області",
                   key="oblasts")
    st.slider("Період", 2019, 2026, key="years")
    st.button("Скинути фільтри", icon=":material/restart_alt:", on_click=reset_filters,
              width="stretch")
    st.caption("Дані: WFP, регіональні ринки, 01.2019–08.2026. Рік 2026 — неповний.")

page = st.navigation(
    [
        st.Page("app_pages/regions.py", title="Куди везти", icon=":material/location_on:",
                help="Зміна ціни за областями за період: де товар подорожчав найбільше."),
        st.Page("app_pages/trend.py", title="Динаміка", icon=":material/show_chart:",
                help="Ціна по місяцях: сірі лінії — області, помаранчева — середня."),
        st.Page("app_pages/table.py", title="Таблиця", icon=":material/table_view:",
                help="Ціни за перший і останній рік періоду, зміна у % і CSV для звіту."),
    ],
    position="top",
)

st.title("Хліб по областях")
st.caption(f"{COMMODITY_UA[st.session_state['commodity']]}, "
           f"{st.session_state['years'][0]} → {st.session_state['years'][1]}")
page.run()
```

Сторінка — звичайний скрипт без функцій-обгорток. Наприклад, динаміка:

```python
# app_pages/trend.py — динаміка ціни по місяцях
import streamlit as st

from app_data import current_selection
from bread_data import monthly_by_oblast, monthly_mean
from charts import trend_chart

sel = current_selection()
trend = trend_chart(monthly_by_oblast(sel["filtered"]), monthly_mean(sel["filtered"]),
                    sel["unit"])
st.plotly_chart(trend, alt=trend.layout.title.text)
st.caption("Наведи на сіру лінію, щоб побачити область. Подвійний клік — повернути масштаб.")
```

`app_pages/regions.py` — KPI і стовпчики з кроків 5–6, `app_pages/table.py` — таблиця й кнопка з кроку 7; повні файли — у [репозиторії](https://github.com/NikoriakViktor/streamlit-bread-dashboard/tree/main/app_pages).

```bash
streamlit run streamlit_app.py
```

![Сторінка «Динаміка»: меню вгорі, сірі лінії областей і помаранчева середня, заголовок «Середня ціна зросла з 22 до 48 грн/кг (×2,2)»](img/st_app_trend.png)

![Сторінка «Таблиця»: ціни 2021 і 2025 за областями, смужки зміни і кнопка CSV](img/st_app_table.png)

- `st.navigation([...], position="top")` повертає обрану сторінку, `page.run()` виконує її файл. Код до `page.run()` (фільтри, заголовок) виконується на **кожній** сторінці.
- Фільтри зберігаються при переході між сторінками, бо віджети створює вхідна точка на кожному запуску, і їхні `key` живуть у `st.session_state`.
- Адреси сторінок беруться з імен файлів: `/trend`, `/table`; перша сторінка — `/`.
- Папка називається `app_pages/`, а не `pages/`: папку `pages/` Streamlit сканує сам (старий спосіб багатосторінкових застосунків), і два способи навігації конфліктували б.

Інший приклад багатосторінкового застосунку і `st.query_params` — у довіднику, розділ [«Кілька сторінок»](../reference/streamlit.md#pages).

---

---

**Перевір самостійно.** Вибери товар на сторінці регіонів і відкрий таблицю. Де зберегти вибір, щоб усі сторінки показували той самий товар?

← [9. Скидання фільтрів через st.session_state](streamlit_09_state.md) · [11. Тема Streamlit у config.toml](streamlit_11_theme.md) →
