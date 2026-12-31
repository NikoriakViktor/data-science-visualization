# Фільтри Streamlit у бічній панелі

Урок 4/13 · [Підготовка](streamlit.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

У папці проєкту виконай `streamlit run step_04_filters.py`.

## Крок 4. Фільтри в бічній панелі { #step-4 }

— Якщо Марта не позначить жодної області, покажу порожню таблицю.

Анна повернула до неї чистий бланк замовлення.

— Я хочу побачити всю Україну. Мені переписати сюди кожну область?

Соломія вже відкрила список і раптом спинилась.

— Я ж сама вчора нічого не вибрала, бо хотіла побачити всі ціни. Як мені відрізнити «нічого не обрали» від «нічого не знайшли»?

— Спершу візьми весь стос. Коли почнеш відкладати аркуші?

— Щойно в списку з’явиться назва. А якщо після цього нічого не залишиться, напишу, для якого запиту немає даних.

— Тоді область у тебе **необов’язковий фільтр**.

Соломія дописала під полем «Залиш порожнім, щоб побачити всі області».

Марта Петрівна питає: «А олію я можу подивитись сама, без тебе?» Анна перекладає це на мову коду: «Що має повернути віджет, щоб далі працювала звичайна функція pandas, яка про Streamlit нічого не знає?» З кроку 2 вона вже знає: віджет повертає просто значення.

Марта Петрівна хоче сама обрати товар, області й роки. Віджети в `with st.sidebar:` потрапляють у бічну панель; кожен повертає значення, яке далі передаємо у звичайну функцію pandas.

```python
# step_04_filters.py — фільтри в бічній панелі
import streamlit as st

from bread_data import COMMODITY_UA, filter_prices, read_prices


@st.cache_data(show_spinner="Читаю ціни WFP…")
def load_prices():
    return read_prices()


prices = load_prices()

with st.sidebar:
    st.header("Фільтри")
    commodity = st.selectbox("Товар", list(COMMODITY_UA), format_func=COMMODITY_UA.get)
    oblasts = st.multiselect("Області", sorted(prices["oblast"].unique()),
                             placeholder="усі області")
    years = st.slider("Період", 2019, 2026, (2021, 2025))

filtered = filter_prices(prices, commodity, oblasts, years)

st.title("Хліб по областях")
st.write(f"{COMMODITY_UA[commodity]}, {years[0]}–{years[1]}: **{len(filtered)}** рядків.")
st.dataframe(filtered.head(20), hide_index=True)
```

Три деталі, які варто помітити:

- `format_func=COMMODITY_UA.get` — у списку видно «Хліб із борошна першого ґатунку», а повертається ключ `"Bread (first grade flour)"`, за яким фільтруємо дані.
- Порожній `st.multiselect` означає «усі області» — так домовились у `filter_prices`. 24 області за замовчуванням зайняли б пів панелі.
- Кортеж `(2021, 2025)` як значення робить зі слайдера діапазон: він повертає два роки.

Сама фільтрація — у `bread_data.py`:

```python
# bread_data.py (фрагмент)
def filter_prices(
    prices: pd.DataFrame,
    commodity: str,
    oblasts: list[str],
    years: tuple[int, int],
) -> pd.DataFrame:
    """Рядки одного товару за роки years; порожній список областей = усі області."""
    mask = (prices["commodity"] == commodity) & prices["year"].between(*years)
    if oblasts:
        mask &= prices["oblast"].isin(oblasts)
    return prices[mask]
```

![Крок 4: фільтри в бічній панелі, 1348 рядків хліба першого ґатунку за 2021–2025](img/st_04_filters.png)

Що повертає кожен віджет і які в них пастки — у довіднику, розділ [«Віджети вводу»](../reference/streamlit.md#widgets).

---

---

**Перевір самостійно.** Вибери олію та одну область. З’ясуй, як відрізнити відсутність записів за рік від нульової ціни у відфільтрованій таблиці.

← [3. Як працює st.cache_data у Streamlit](streamlit_03_cache.md) · [5. Картки KPI та зміна ціни зі st.metric](streamlit_05_kpi.md) →
