# Макет Streamlit із вкладками й колонками

Урок 8/13 · [Підготовка](streamlit.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

У папці проєкту виконай `streamlit run step_08_layout.py`.

## Крок 8. Макет: вкладки й колонки { #step-8 }

— Усе вмістилося, — зраділа Соломія.

Тарас розгорнув телефон і показав їй перший екран. Самі фільтри.

— А де число, яке я повинен назвати водієві?

— Унизу… Я навіть не знаю, скільки разів тобі доведеться гортати.

Анна склала роздруківку вчетверо.

— Якби він устиг розгорнути тільки одну частину?

— Залишу нагорі три числа. Графік і таблицю можна відкривати окремо.

— Це **візуальна ієрархія**. А як перевіриш, чи вона працює?

Соломія дала телефон Марті й попросила знайти зміну ціни, не розгортаючи таблиці.

Сторінка стала довгою: KPI, два графіки, таблиця. Марта Петрівна має бачити головне без прокрутки. Анна лишає KPI вгорі, а решту розкладає по вкладках: першою — «Області», бо це відповідь на «куди везти».

🤔 **Як думаєш:** Марта Петрівна відкрила сторінку на вкладці «Області» і на «Динаміку» не дивиться. Скільки графіків Plotly Python будує при кожному перезапуску?

1. Один — лише видиму вкладку.
2. Два — обидва, і стовпчики, і лінію.

Нове порівняно з кроком 7:

```python
# step_08_layout.py — макет: KPI зверху, решта по вкладках
import streamlit as st

# ...
st.set_page_config(page_title="Хліб по областях", page_icon=":material/bakery_dining:",
                   layout="wide")

# ...
tab_regions, tab_trend, tab_table = st.tabs(["Області", "Динаміка", "Таблиця"])

with tab_regions:
    bars = change_chart(table, years)
    st.plotly_chart(bars, alt=bars.layout.title.text)
    if missing := missing_oblasts(filtered, table):
        st.caption("Без даних за обидва роки, тому не в порівнянні: " + ", ".join(missing) + ".")

with tab_trend:
    trend = trend_chart(monthly_by_oblast(filtered), monthly_mean(filtered), unit)
    st.plotly_chart(trend, alt=trend.layout.title.text)

with tab_table:
    left, right = st.columns([3, 1])
    with left:
        st.dataframe(
            # ... той самий column_config, що в кроці 7
        )
    with right:
        st.download_button(
            "Завантажити CSV",
            data=table.round(2).to_csv(index=False).encode("utf-8-sig"),
            file_name=csv_name(commodity, years),
            mime="text/csv",
            icon=":material/download:",
            width="stretch",
        )
        st.caption("Файл відкривається в Excel з кирилицею: кодування UTF-8 з BOM.")
```

![Крок 8: широка сторінка, KPI в рядок і вкладки «Області · Динаміка · Таблиця»](img/st_08_tabs.png)

- `st.set_page_config(layout="wide")` — сторінка на всю ширину вікна, назва й іконка вкладки браузера. Іконки `:material/...:` — це Material Symbols.
- `st.columns([3, 1])` — дві колонки з пропорцією ширин 3 : 1.
- `width="stretch"` розтягує кнопку на всю ширину колонки (кнопки за замовчуванням вузькі, за розміром тексту).

??? success "Перевір себе"

    Варіант 2. `AppTest` для `step_08_layout.py` знаходить на сторінці три вкладки і **два** елементи `plotly_chart`, хоча відкрита лише одна вкладка. Блоки `with tab_...:` — звичайний код, і Python виконує їх усі; вкладка лише ховає результат у браузері.

!!! tip "Вкладки не економлять обчислень"
    `st.tabs` лише ховає вміст: при кожному перезапуску Python виконує код **усіх** вкладок, і браузер отримує обидва графіки. Тут це дешево. Якщо у вкладці щось важке (запит до бази, модель), винеси його на окрему сторінку ([крок 10](streamlit_10_pages.md#step-10)) або вмикай перемикачем `st.segmented_control` з `if`.

Усі контейнери (`st.sidebar`, `st.columns`, `st.tabs`, `st.expander`, `st.container`) — у довіднику, розділ [«Макет»](../reference/streamlit.md#layout).

---

---

**Перевір самостійно.** Розмісти показники над графіками у st.columns. Яку відповідь побачить Марта, якщо відкриє сторінку й не перейде на іншу вкладку?

← [7. Таблиця Streamlit і завантаження CSV](streamlit_07_csv.md) · [9. Скидання фільтрів через st.session_state](streamlit_09_state.md) →
