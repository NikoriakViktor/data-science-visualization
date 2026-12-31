# Дашборд «Хлібний кошик» на Dash

Код до розділу книги «Dash і Plotly: дашборд для Марти Петрівни крок за кроком»
(`docs/dashboards/dash.md`). Дані — ціни WFP і курс FAO з теки `data/` у корені репозиторію:
застосунок сам шукає її, піднімаючись від своєї теки вгору, тож запускай його з клону репозиторію.

[![Карта ринків WFP](../../docs/dashboards/img/dash_markets.png)](../../docs/dashboards/dash.md#leaflet)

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
| `app.py`, `pages/` | фінальний застосунок: три сторінки (`use_pages=True`) |
| `data.py` | читання CSV один раз (`lru_cache`) і функції pandas |
| `figures.py` | фігури Plotly у стилі SWD |
| `components.py` | KPI-картки |
| `assets/style.css` | стилі; Dash підключає їх сам |
| `tests/` | тести: функції, callbacks, один браузерний тест `dash_duo` |
| `Dockerfile` | образ для деплою; збирати з кореня репозиторію |

## Тести

```bash
pip install pytest "dash[testing]"
python -m pytest tests -q
```

Браузерний тест `tests/test_ui.py` потребує Chrome і `chromedriver` у `PATH`; без них він пропускається.

## Сервер

```bash
gunicorn app:server --bind 0.0.0.0:8050      # Linux / macOS; на Windows — через WSL
```


## Карта України

На «Огляді» вибери товар, одиницю та роки, натисни «Показати», перейди на [локальну карту](http://127.0.0.1:8050/map). За замовчуванням відкривається останній доступний місяць для цієї вибірки. Для молока в літрах він може бути іншим, ніж для хліба в кілограмах.

- [pages/markets.py](pages/markets.py) містить дерево компонентів і два callbacks. Спочатку оновлюються місяці, потім точки, заголовок, підсумок і таблиця.
- Колір залежить від медіани вибраного місяця. Кожен ринок має однакову вагу. Фіолетова точка об’єднує кілька ринків з однаковими координатами. Натисни на Київ, щоб прочитати обидві ціни за серпень 2026 року для хліба першого ґатунку.
- Δ у таблиці й підказці порівнює той самий ринок із попереднім календарним місяцем у межах вибраних років. У серпні 2026 для цього хліба `Kyiv` має 0,00, а `Kyiv city` +1,44 грн/кг. Прочерк означає, що пари немає.
- [ukraine.geojson](ukraine.geojson) — оглядовий контур України з Кримом для навчальної карти. Джерело — [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) через [world-atlas 2, countries-50m](https://github.com/topojson/world-atlas). До контуру України приєднано полігон Криму, спільну лінію прибрано. Координати округлено до чотирьох десяткових знаків. Тайли й API-ключі не потрібні.

## Безкоштовний вебсервіс на Render

1. Створи fork усієї книги, щоб зберегти обидва CSV в корені. У [Render](https://dashboard.render.com/) обери **New → Blueprint** і підключи fork.
2. Вибери гілку з картою. У **Blueprint Path** впиши `projects/dash_bread/render.yaml`. Конфігурація [render.yaml](render.yaml) збирає застосунок з кореня, запускає Gunicorn на порту Render і перевіряє `/_dash-layout`.
3. Перед створенням перевір, що пропонується один **Free Web Service**. Після статусу Live відкрий видану адресу та додай `/map`. У приватному вікні перевір 22 ринки, 21 точку й 55,82 грн/кг за серпень 2026 року з початковими фільтрами.
4. [Безкоштовний план](https://render.com/docs/free) має ліміти трафіку та збірки. Після 15 хвилин без вхідного трафіку сервіс засинає. На робочий простір спільно надається 750 годин на місяць.

[Розділ книги](../../docs/dashboards/dash.md) · [Dash Layout](https://dash.plotly.com/layout) · [Callbacks](https://dash.plotly.com/basic-callbacks) · [Dash Leaflet](https://www.dash-leaflet.com/) · [Render Blueprints](https://render.com/docs/infrastructure-as-code)
