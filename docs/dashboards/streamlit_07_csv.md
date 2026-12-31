# Таблиця Streamlit і завантаження CSV

Урок 7/13 · [Підготовка](streamlit.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

У папці проєкту виконай `streamlit run step_07_table.py`.

## Крок 7. Таблиця і завантаження CSV { #step-7 }

— Надішлю рівно те, що бачить Марта, — пообіцяла Соломія.

За хвилину Тарас перепитав, чому в нього в таблиці три області, якщо в листі йдеться про дві.

— Я ж прибрала третю з екрана. Навіть знімок маю. А звідки я взяла файл?

Анна поклала поруч оригінал відомості й виписку з двома рядками.

— Який аркуш ти віддала на копіювання?

— Оригінал… Треба один раз відібрати рядки й уже з них зробити і таблицю, і файл.

— А перетворення цих рядків на текст CSV називається **серіалізацією**.

Соломія відкрила завантажений файл у редакторі. Тепер областей було дві. А от заголовки її здивували.

Марта Петрівна питає: «А як мені переслати ці цифри донорам? Скриншот вони не відкриють в Excel».

Марта Петрівна пересилає цифри донорам, тому під графіками — таблиця, яку можна скачати. `column_config` задає людські назви стовпців, формат чисел і смужку прогресу замість голого відсотка.

🤔 **Як думаєш:** на екрані стовпець називається «Область». Що буде в першому рядку завантаженого CSV?

1. `Область,2021, грн/кг,2025, грн/кг,Зміна, %` — як на екрані.
2. `oblast,price_first,price_last,change_pct` — як у DataFrame.

Нове порівняно з кроком 6:

```python
# step_07_table.py — таблиця з column_config і завантаження CSV
# ...
st.subheader("Таблиця для звіту")
st.dataframe(
    table,
    hide_index=True,
    column_config={
        "oblast": st.column_config.TextColumn("Область"),
        "price_first": st.column_config.NumberColumn(f"{years[0]}, грн/{unit}", format="%.2f"),
        "price_last": st.column_config.NumberColumn(f"{years[1]}, грн/{unit}", format="%.2f"),
        "change_pct": st.column_config.ProgressColumn(
            "Зміна, %", format="%.1f%%", min_value=0.0,
            max_value=float(max(table["change_pct"].max(), 1.0)),
        ),
    },
    alt="Зміна ціни за областями",
)
st.download_button(
    "Завантажити CSV",
    data=table.round(2).to_csv(index=False).encode("utf-8-sig"),
    file_name=csv_name(commodity, years),
    mime="text/csv",
    icon=":material/download:",
)
```

![Крок 7: таблиця з назвами стовпців «Область», «2021, грн/кг», «2025, грн/кг», смужками зміни і кнопкою «Завантажити CSV»](img/st_07_table.png)

??? success "Перевір себе"

    Варіант 2. CSV робить `table.to_csv(...)`, а `table` — той самий DataFrame зі стовпцями `oblast`, `price_first`, `price_last`, `change_pct`. `column_config` живе лише у `st.dataframe` і про файл нічого не знає. Якщо донорам потрібні українські назви — перейменуй стовпці через `table.rename(columns=...)` перед `to_csv`.

- `column_config` змінює лише **показ**: у DataFrame стовпці так і лишаються `price_first`, `change_pct`, і в CSV потрапляють саме ці імена.
- `encode("utf-8-sig")` додає на початок файлу мітку BOM. За нею Excel розпізнає кодування UTF-8 і показує кирилицю в назвах областей.
- `csv_name("Bread (first grade flour)", (2021, 2025))` дає `bread_first_grade_flour_2021_2025.csv` — ім'я без пробілів і дужок.

Таблиці, редагування і вибір рядків — у довіднику, розділ [«Дані й графіки»](../reference/streamlit.md#data); інші способи віддати файл — розділ [«Файли»](../reference/streamlit.md#files).

---

---

**Перевір самостійно.** Відфільтруй дві області й завантаж CSV через st.download_button. Звір назви областей і кількість рядків у файлі з таблицею на екрані.

← [6. Графіки Plotly у Streamlit](streamlit_06_charts.md) · [8. Макет Streamlit із вкладками й колонками](streamlit_08_layout.md) →
