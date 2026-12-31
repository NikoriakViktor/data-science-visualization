# Set a Streamlit theme in config.toml

Lesson 11/13 · [Setup](streamlit.md#setup) · [Project files](https://github.com/NikoriakViktor/streamlit-bread-dashboard)

From the project directory run `streamlit run streamlit_app.py`.

## Step 11. Theme and `.streamlit/config.toml` { #step-11 }

“It’s clear. Green for a fall, red for a rise.”

Anna handed Solomiia a monochrome printout.

“And here?”

“Two grey arrows… I can’t even tell if the price fell or the printer ran low on ink.”

Anna covered the arrows.

“What could go before the number?”

“A plus or minus sign. I’ll label the lines on the chart too.”

“Showing the same information in more than one way is **redundant encoding**.”

Solomiia kept the printout. She’d test every new palette in monochrome.

Marta Petrivna opens the dashboard and asks: "Why are the buttons the same colour as everyone's?" Anna wants colour in the dashboard to work as in the charts: orange means "bread" and "look here". You could put CSS into the page, but it breaks as soon as Streamlit changes its markup. So she takes the built-in theme: five lines in a file, no code at all.

The app colours are set by the `.streamlit/config.toml` file next to `streamlit_app.py`. It is already in the project folder, so you have seen the theme on all the screenshots: the orange slider and tabs.

```toml
# App theme. Streamlit reads this file from .streamlit/ next to streamlit_app.py.
[theme]
base = "light"
primaryColor = "#b5541c"          # a darker shade of orange: white text on a button is readable
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f5f5f5"
textColor = "#1a1a1a"
```

- **Where Streamlit looks for the file.** Streamlit 1.68 reads `.streamlit/config.toml` from the home folder, from the current terminal folder and from the folder of the main script; a later one overrides an earlier one. So the theme applies even if you start the app from the folder above (`streamlit run streamlit-bread-dashboard/streamlit_app.py`).
- **Contrast.** The chart accent `#e07b39` from the Matplotlib chapter has a contrast of 2.97 : 1 on white, which is not enough for white text on a button. For the theme we took `#b5541c` (4.94 : 1), for the charts `#d46b2b` (3.54 : 1, enough for bars and lines).
- You do not need to restart the server: Streamlit watches `config.toml`. We changed `primaryColor` while the server was running, and after reloading the page in the browser (`F5`) the slider changed colour.

`set_page_config`, secrets in `.streamlit/secrets.toml` and other settings are in the reference page, section ["Settings and secrets"](../reference/streamlit.md#config).

---

---

**Try it yourself.** Change the theme’s primary colour. Check whether a reader can tell a price rise from a fall without relying on colour.

← [10. Build a multipage Streamlit app](streamlit_10_pages.md) · [12. Test Streamlit with pytest and AppTest](streamlit_12_tests.md) →
