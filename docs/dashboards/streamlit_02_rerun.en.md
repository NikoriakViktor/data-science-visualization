# Why Streamlit reruns your script

Lesson 2/13 · [Setup](streamlit.md#setup) · [Project files](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

From the project directory run `streamlit run step_02_rerun.py`.

## Step 2. The rerun model { #step-2 }

Remember the [call to the school](index.md#dispatch)? Solomiia put `print("start")` above the time selector in `projects/dispatch/streamlit_app.py`. The terminal printed `start` on the first run.

“Now I’ll pick 10:03. We’ve already passed the line at the top, so it won’t print again.”

It did.

“Then why is School still selected? If the file starts over, who remembers what I chose?”

Anna turned to a blank page in her notebook. She left a tab marked School on the cover.

“Write the report again. Who’s it for?”

“The school. The tab’s still there. Oh, the selection survived the new run. I just have to read it again and calculate the result.”

In this app a widget change triggers a **script rerun**. Streamlit keeps the widget selection in the session. When the script reaches the same `selectbox` with key `place` again, it gets the current value.

Solomiia tested it herself. She changed only the date to November 4. School stayed selected. A warning about the missing log replaced yesterday’s four parcels.

**Try it with prices now.** What will run again if you change only the year?

Taras pulled up a chair.

“When Marta Petrivna moves the slider, does Python wait for her like it does for `input()`?”

“Let’s see.” Solomiia put a `print` at the very top of the file. “If it starts over, we’ll see it in the terminal.”

This is the most important step. We add a year slider and print to the terminal what happens on every action. For now we read the data with the `read_prices()` function from `bread_data.py` (we will look at it in step 3), **without a cache**.

```python
# step_02_rerun.py — the rerun model: every action runs the file from the first line
import time

import streamlit as st

from bread_data import num, read_prices

started = time.perf_counter()
prices = read_prices()  # no cache: we read the CSV on every rerun
print(f"▶ скрипт стартував: read_prices() {time.perf_counter() - started:.2f} с, {len(prices)} рядків")

st.title("Хліб по областях")

year = st.slider("Рік", 2019, 2026, 2025)
print(f"  slider повернув {year}")

bread = prices[(prices["commodity"] == "Bread (first grade flour)") & (prices["year"] == year)]
st.write(f"Хліб першого ґатунку в {year} році: у середньому **{num(bread['price'].mean(), 2)} грн/кг**.")
```

The messages say `script started` (`скрипт стартував`), `slider returned` (`slider повернув`) and "first grade bread in year N: on average X UAH/kg".

```bash
streamlit run step_02_rerun.py
```

🤔 **Predict first:** Anna opens the page and moves the slider one year back twice. How many times will the line `▶ скрипт стартував` appear in the terminal?

1. Once: the file runs when the page opens, and the slider only changes a number.
2. Twice: once for each slider move.
3. Three times: on opening and after each move.

We opened the page and moved the slider one year back twice. In the terminal:

```text
▶ скрипт стартував: read_prices() 0.06 с, 16671 рядків
  slider повернув 2025
▶ скрипт стартував: read_prices() 0.06 с, 16671 рядків
  slider повернув 2024
▶ скрипт стартував: read_prices() 0.05 с, 16671 рядків
  slider повернув 2023
```

??? success "Check yourself"

    Option 3: three times. `AppTest` (step 12), which runs the file without a browser, gives the same: opening and two slider changes give three `▶ скрипт стартував` lines, and the CSV is read again every time. Python does not wait for the slider: every action runs the file from the first line, and `st.slider` simply returns the current value.

Every widget change **runs the whole file again, from the first line to the last**: three times "script started", three CSV reads. `st.slider` does not "wait" for the user: it returns the current value, and the code below works with it like with an ordinary variable.

What happens during one user action:

```mermaid
sequenceDiagram
    participant U as Marta Petrivna
    participant B as browser
    participant S as Streamlit server
    participant P as step_02_rerun.py
    U->>B: moves the slider to 2024
    B->>S: WebSocket: slider = 2024
    S->>P: run the file from the first line
    P->>P: read_prices(): CSV from disk, 0.06 s
    P->>S: st.title, st.slider → 2024, st.write
    S-->>B: new page elements
    B-->>U: "on average … UAH/kg" for 2024
```

The next steps follow from this: expensive operations must be cached ([step 3](streamlit_03_cache.md#step-3)), and values that must survive a rerun go into `st.session_state` ([step 9](streamlit_09_state.md#step-9)). Details are in the reference page, section ["The main idea: the script reruns from top to bottom"](../reference/streamlit.md#rerun).

??? question "Check yourself"

    How many times will `read_prices()` run if you open the page and move the slider five times?

??? success "Answer"

    Six: once on opening and once for each change. 0.06 s is a trifle, but with a file of a million rows or a database query every click would wait for seconds.

---

---

**Try it yourself.** Move the year slider once. How many messages will the terminal show including the initial run? Test your prediction.

← [1. Streamlit in 13 lessons. Run your first app](streamlit.md) · [3. How st.cache_data works in Streamlit](streamlit_03_cache.md) →
