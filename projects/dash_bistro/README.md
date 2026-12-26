# Bistro Analytics на Dash

Код до розділу книги [«Dash від нуля: Bistro Analytics крок за кроком»](https://nikoriak.dev/data-science-visualization/reference/dash_zero_to_hero/).
Той самий дашборд на Streamlit: [`streamlit-restaurant-dashboard`](https://github.com/NikoriakViktor/streamlit-restaurant-dashboard); `pipeline.py` в обох однаковий.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                      # → http://127.0.0.1:8050
```

Інтернет для даних не потрібен: 244 чеки набору `tips` ідуть разом з plotly.

| Файл | Що в ньому |
|---|---|
| `step_01_run.py` … `step_07_upload.py` | кроки 1–7, кожен запускається окремо |
| `app.py` | усе разом (крок 8) |
| `pipeline.py` | розрахунки без інтерфейсу |
| `figures.py`, `components.py` | графіки й картки |
| `uploads.py` | перевірка CSV |
| `tests/` | `pip install pytest`, потім `pytest -q` |
| `Dockerfile` | `docker build -t bistro-dash .` |

Свій CSV має стовпці `total_bill, tip, sex, smoker, day, time, size`; дні — `Thur`, `Fri`, `Sat`, `Sun`.
