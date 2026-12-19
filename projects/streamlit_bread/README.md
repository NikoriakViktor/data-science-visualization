# Хліб по областях — дашборд на Streamlit

Код до сторінки книги [«Streamlit: дашборд для Марти Петрівни крок за кроком»](https://nikoriak.dev/data-science-visualization/dashboards/streamlit/).
Дані — `data/wfp_food_prices_ukr.csv` у корені репозиторію; застосунок сам знаходить папку `data/`, тому запускай його з клону.

## Запуск

```bash
git clone https://github.com/NikoriakViktor/data-science-visualization.git
cd data-science-visualization/projects/streamlit_bread
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py     # фінальний застосунок
streamlit run step_04_filters.py   # або будь-який крок
```

## Що тут

| Файл | Що робить |
|---|---|
| `step_01_hello.py` … `step_09_state.py` | кроки з книги, кожен запускається окремо |
| `streamlit_app.py`, `app_pages/` | фінальний застосунок: фільтри + три сторінки |
| `bread_data.py` | читання й обробка даних, без Streamlit |
| `charts.py` | графіки Plotly |
| `app_data.py` | кеш і фільтри, спільні для сторінок |
| `.streamlit/config.toml` | тема |
| `tests/` | `pytest`: логіка й інтерфейс (`AppTest`) |
| `Dockerfile` | образ; збирати з кореня репозиторію |

## Тести

```bash
pip install pytest
pytest            # з цієї папки
```

## Docker

```bash
cd ../..           # корінь репозиторію
docker build -f projects/streamlit_bread/Dockerfile -t bread-dashboard .
docker run --rm -p 8501:8501 bread-dashboard
```
