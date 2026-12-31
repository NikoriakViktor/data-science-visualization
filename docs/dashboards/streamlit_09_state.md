# Скидання фільтрів через st.session_state

Урок 9/13 · [Підготовка](streamlit.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

У папці проєкту виконай `streamlit run step_09_state.py`.

## Крок 9. Стан: кнопка «Скинути фільтри» { #step-9 }

— Поставлю скидання відразу під списком, — сказала Соломія. — Адже кнопка під ним.

Анна намалювала три клітинки. У першій написала «Показати список», в останній «Очистити вибір».

— Який вибір ти вже показала?

— Старий. А новий ще не встигла записати… Як мені переставити дію, якщо кнопка має лишитися внизу?

Анна подала їй гумку.

— Зітру вибір до того, як намалюю список удруге. Кнопка лишиться там, де була.

— Функція, яку Streamlit виконає перед повторним проходом скрипту, називається **callback**.

Соломія дописала в ту саму функцію повернення початкових років.

Марта Петрівна наклацала області, змінила роки — і питає: «А як повернути все як було?» Анна ставить собі складніше питання: «Скрипт щоразу починається з першого рядка. Як одна кнопка може змінити значення **інших** віджетів — і де ці значення живуть між перезапусками?»

Кнопка «Скинути фільтри» має змінити значення **інших** віджетів. Для цього віджети отримують `key`, і їхні значення живуть у `st.session_state` — словнику, який переживає перезапуски.

**Наївна спроба.** Анна вже знає про `key` і `st.session_state` і пише найочевидніше: під мультиселектом — `if st.button("Скинути фільтри"):`, а в ньому `st.session_state["oblasts"] = []`.

🤔 **Як думаєш:** Марта Петрівна обрала Львівську і тисне «Скинути фільтри». Що станеться?

1. Мультиселект очиститься.
2. Нічого: очиститься лише при наступному кліку.
3. На сторінці з'явиться помилка.

Нове порівняно з кроком 8:

```python
# step_09_state.py — стан: значення фільтрів у st.session_state і кнопка «Скинути»
# ...
DEFAULTS = {"commodity": "Bread (first grade flour)", "oblasts": [], "years": (2021, 2025)}
for name, value in DEFAULTS.items():
    st.session_state.setdefault(name, value)


def reset_filters():
    """Колбек кнопки: виконується ДО перезапуску, тож віджети ще не створені."""
    for name, value in DEFAULTS.items():
        st.session_state[name] = value


prices = load_prices()

with st.sidebar:
    st.header("Фільтри")
    commodity = st.selectbox("Товар", list(COMMODITY_UA), format_func=COMMODITY_UA.get,
                             key="commodity")
    oblasts = st.multiselect("Області", sorted(prices["oblast"].unique()),
                             placeholder="усі області", key="oblasts")
    years = st.slider("Період", 2019, 2026, key="years")
    st.button("Скинути фільтри", icon=":material/restart_alt:", on_click=reset_filters,
              width="stretch")
```

![Крок 9: під фільтрами з'явилась кнопка «Скинути фільтри»](img/st_09_state.png)

Порядок подій після кліку:

1. Streamlit викликає колбек `reset_filters` — **до** перезапуску скрипту.
2. Колбек записує значення за замовчуванням у `st.session_state["commodity"]`, `["oblasts"]`, `["years"]`.
3. Скрипт виконується з першого рядка, і віджети з цими `key` показують нові значення.

Значення за замовчуванням тепер живуть в одному місці — `DEFAULTS`. У самих віджетах їх більше немає (`st.slider("Період", 2019, 2026, key="years")` — без `(2021, 2025)`).

??? success "Перевір себе"

    Варіант 3. Ми запустили наївну версію через `AppTest`: після вибору Львівської і кліку на кнопку скрипт падає з `StreamlitWidgetAlreadyInstantiatedError` — повний текст у блоці нижче. Код у `if st.button(...)` виконується **після** того, як мультиселект у цьому запуску вже створено, а змінювати стан створеного віджета не можна. Колбек `on_click` виконується **до** перезапуску, коли віджетів ще немає, — тому версія з `reset_filters` працює.

!!! warning "Типова помилка: змінити стан після створення віджета"
    Інтуїтивний код — перевірити кнопку через `if` і там очистити фільтр:

    ```python
    oblasts = st.multiselect("Області", ["Львівська", "Херсонська"], key="oblasts")
    if st.button("Скинути фільтри"):
        st.session_state["oblasts"] = []
    ```

    Після кліку на сторінці помилка:

    ```text
    streamlit.errors.StreamlitWidgetAlreadyInstantiatedError: `st.session_state['oblasts']` cannot be modified after the widget with that key is instantiated. Assign `st.session_state['oblasts']` before creating the widget, or update it from an `on_change` or `on_click` callback, which runs before the widget is instantiated. ...
    ```

    У момент, коли виконується `if st.button(...)`, мультиселект у цьому запуску вже створено. Виправлення — те, що підказує сам текст помилки: колбек `on_click`, як у `step_09_state.py`.

!!! warning "Типова помилка: значення і в `session_state`, і в аргументі віджета"
    Якщо залишити `st.slider("Період", 2019, 2026, (2019, 2026), key="years")` і водночас записати `years` у `st.session_state`, Streamlit візьме значення зі стану і попередить:

    ```text
    The widget with key "years" was created with a default value but also had its value set via the Session State API.
    ```

    Значення за замовчуванням має бути в одному місці. Ми тримаємо їх у `DEFAULTS`.

Колбеки, `key` і стан між перезапусками — у довіднику, розділи [«Стан»](../reference/streamlit.md#state) і [«Колбеки»](../reference/streamlit.md#callbacks).

---

---

**Перевір самостійно.** Зміни два фільтри, скинь їх кнопкою й посунь повзунок. Перевір, які значення зберігаються після наступного запуску скрипту.

← [8. Макет Streamlit із вкладками й колонками](streamlit_08_layout.md) · [10. Кілька сторінок у Streamlit](streamlit_10_pages.md) →
