# Reset Streamlit filters with st.session_state

Lesson 9/13 · [Setup](streamlit.md#setup) · [Project files](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

From the project directory run `streamlit run step_09_state.py`.

## Step 9. State: a "Reset filters" button { #step-9 }

“I’ll put the reset right below the list,” Solomiia said. “That’s where the button goes.”

Anna drew three boxes. In the first she wrote “Display list” and in the last “Clear selection”.

“Which selection have you already shown?”

“The old one. I haven’t written the new one yet… How do I move the action if the button has to stay at the bottom?”

Anna handed her an eraser.

“I’ll clear the selection before I draw the list again. The button can stay put.”

“The function Streamlit runs before the script reruns is called a **callback**.”

Solomiia added a line to restore the original years in the same function.

Marta Petrivna has clicked regions, changed years, and asks: "How do I put everything back as it was?" Anna asks herself a harder question: "The script starts from the first line every time. How can one button change the values of **other** widgets, and where do these values live between reruns?"

A "Reset filters" button must change the values of **other** widgets. For this the widgets get a `key`, and their values live in `st.session_state`, a dictionary that survives reruns.

**The naive attempt.** Anna already knows about `key` and `st.session_state` and writes the most obvious thing: under the multiselect, `if st.button("Скинути фільтри"):`, and inside it `st.session_state["oblasts"] = []`.

🤔 **Predict first:** Marta Petrivna chose Lviv oblast and presses "Reset filters" (`Скинути фільтри`). What happens?

1. The multiselect is cleared.
2. Nothing: it will be cleared only on the next click.
3. An error appears on the page.

What is new compared with step 8:

```python
# step_09_state.py — state: filter values in st.session_state and a "Reset" button
# ...
DEFAULTS = {"commodity": "Bread (first grade flour)", "oblasts": [], "years": (2021, 2025)}
for name, value in DEFAULTS.items():
    st.session_state.setdefault(name, value)


def reset_filters():
    """Button callback: runs BEFORE the rerun, so the widgets are not created yet."""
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

![Step 9: a "Скинути фільтри" button appeared under the filters](img/st_09_state.png)

The order of events after a click:

1. Streamlit calls the `reset_filters` callback **before** the script reruns.
2. The callback writes the default values into `st.session_state["commodity"]`, `["oblasts"]`, `["years"]`.
3. The script runs from the first line, and the widgets with these `key`s show the new values.

The default values now live in one place, `DEFAULTS`. The widgets themselves no longer have them (`st.slider("Період", 2019, 2026, key="years")`, without `(2021, 2025)`).

??? success "Check yourself"

    Option 3. We ran the naive version with `AppTest`: after choosing Lviv oblast and clicking the button the script fails with `StreamlitWidgetAlreadyInstantiatedError` (the full text is in the block below). The code inside `if st.button(...)` runs **after** the multiselect has already been created in this run, and the state of a created widget cannot be changed. The `on_click` callback runs **before** the rerun, when there are no widgets yet, so the version with `reset_filters` works.

!!! warning "Typical mistake: changing state after the widget is created"
    The intuitive code checks the button with `if` and clears the filter there:

    ```python
    oblasts = st.multiselect("Області", ["Львівська", "Херсонська"], key="oblasts")
    if st.button("Скинути фільтри"):
        st.session_state["oblasts"] = []
    ```

    After a click the page shows an error:

    ```text
    streamlit.errors.StreamlitWidgetAlreadyInstantiatedError: `st.session_state['oblasts']` cannot be modified after the widget with that key is instantiated. Assign `st.session_state['oblasts']` before creating the widget, or update it from an `on_change` or `on_click` callback, which runs before the widget is instantiated. ...
    ```

    At the moment `if st.button(...)` runs, the multiselect has already been created in this run. The fix is what the error text itself suggests: an `on_click` callback, as in `step_09_state.py`.

!!! warning "Typical mistake: a value both in `session_state` and in the widget argument"
    If you keep `st.slider("Період", 2019, 2026, (2019, 2026), key="years")` and at the same time write `years` into `st.session_state`, Streamlit takes the value from the state and warns:

    ```text
    The widget with key "years" was created with a default value but also had its value set via the Session State API.
    ```

    The default value must be in one place. We keep them in `DEFAULTS`.

Callbacks, `key` and state between reruns are in the reference page, sections ["State: `st.session_state`"](../reference/streamlit.md#state) and ["Callbacks: `on_click` and `on_change`"](../reference/streamlit.md#callbacks).

---

---

**Try it yourself.** Change two filters, press Reset and move a slider. Check which values survive the next script run.

← [8. Streamlit layouts with tabs and columns](streamlit_08_layout.md) · [10. Build a multipage Streamlit app](streamlit_10_pages.md) →
