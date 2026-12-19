# Дашборд «Хлібний кошик» на Dash

Код до розділу книги «Dash і Plotly: дашборд для Марти Петрівни крок за кроком»
(`docs/dashboards/dash.md`). Дані — ціни WFP і курс FAO з теки `data/` у корені репозиторію:
застосунок сам шукає її, піднімаючись від своєї теки вгору, тож запускай його з клону репозиторію.

## Запуск

```bash
git clone https://github.com/NikoriakViktor/data-science-visualization.git
cd data-science-visualization/projects/dash_bread
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                      # → http://127.0.0.1:8050
```

Кожен крок розділу — окремий файл, який запускається так само: `python step_05_callback.py`.

| Файл | Що в ньому |
|---|---|
| `step_01_hello.py` … `step_09_tabs_store.py` | кроки 1–9 розділу |
| `app.py`, `pages/` | фінальний застосунок: дві сторінки (`use_pages=True`) |
| `data.py` | читання CSV один раз (`lru_cache`) і функції pandas |
| `figures.py` | фігури Plotly у стилі SWD |
| `components.py` | KPI-картки |
| `assets/style.css` | стилі; Dash підключає їх сам |
| `tests/` | тести: функції, callbacks, один браузерний тест `dash_duo` |
| `Dockerfile` | образ для деплою; збирати з кореня репозиторію |

## Тести

```bash
pip install pytest "dash[testing]"
pytest tests -q
```

Браузерний тест `tests/test_ui.py` потребує Chrome і `chromedriver` у `PATH`; без них він пропускається.

## Сервер

```bash
gunicorn app:server --bind 0.0.0.0:8050      # Linux / macOS; на Windows — через WSL
```
