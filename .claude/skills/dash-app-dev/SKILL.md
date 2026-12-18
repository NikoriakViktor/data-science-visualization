---
name: dash-app-dev
description: Use when building, developing, testing, previewing, or debugging a Dash (Plotly Dash) app, or when you need to see/screenshot a running Dash app — drive it with the dash_duo fixture as the agent's eyes instead of Playwright or a browser MCP.
---

# Dash app development with `dash_duo` as your eyes

## The reframe

`dash.testing`'s `dash_duo` fixture is normally described as a tool for *writing tests*.
But it is also the fastest way for you, an AI coding agent, to actually **see and drive a
running Dash app** while developing it. With `dash_duo` you can:

- **Start the app and stop it automatically** — no leftover processes.
- **Interact dynamically** — click buttons, type into inputs, select dropdowns.
- **Take screenshots** — capture the rendered UI to reason about layout and state.
- **Read the browser console** — catch clientside/JS errors the server never sees.

This gives you *vision* into the app, and it is faster and lighter than driving a separate
browser through Playwright or a browser-automation MCP, because the server and browser are
managed together in one process and torn down cleanly.

## Prerequisites

```bash
pip install "dash[testing]"
```

Plus a browser and matching driver on PATH (Chrome + `chromedriver` is the common choice;
`webdriver-manager` can fetch one). Run headless in agent/CI environments.

## The mechanism: a throwaway test as an automation script

`dash_duo` is a pytest fixture, so you use it by writing a small throwaway test file and
running it headless. The test *is* the automation script:

```python
# test_scratch.py  — a throwaway "look at my app" script
from app import app  # your Dash app object

def test_look(dash_duo):
    dash_duo.start_server(app)                     # starts + auto-stops the server
    dash_duo.wait_for_element("#name")             # wait, don't sleep
    dash_duo.find_element("#name").send_keys("Ada")
    dash_duo.wait_for_text_to_equal("#greeting", "Hello, Ada!")
    dash_duo.driver.save_screenshot("look.png")    # inspect the rendered UI
    assert dash_duo.get_logs() == []               # no browser console errors
```

Run it, then read the screenshot and the output:

```bash
pytest test_scratch.py --headless -xvs
```

## Most useful `dash_duo` APIs

- `dash_duo.start_server(app)` — launch the app (auto-stopped at test teardown).
- `dash_duo.find_element(sel)` / `find_elements(sel)` — locate by CSS selector.
- element `.click()`, `.send_keys("text")` — interact.
- `dash_duo.wait_for_element(sel)`, `dash_duo.wait_for_text_to_equal(sel, text)`,
  `dash_duo.wait_for_element_by_css_selector(sel)` — **always wait via these helpers**;
  never poll with a raw `until(lambda: find_element(...))`, which flakes on re-renders.
- `dash_duo.driver.save_screenshot("path.png")` — raw Selenium screenshot (works anywhere).
- `dash_duo.percy_snapshot("name")` — visual snapshot when Percy is configured.
- `dash_duo.get_logs()` — browser console logs (clientside JS errors).
- `dash_duo.server_url` — the running app's base URL.

## Guardrails

- Always use the `wait_for_*` helpers instead of fixed sleeps or raw `until(...)` polling —
  raw polling flakes on re-renders.
- Run headless outside of interactive debugging.
- Keep scratch/exploration test files out of the committed test suite (or delete them),
  or promote them into real regression tests once the behavior is verified.
