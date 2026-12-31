# Картки KPI та CSS у Dash

Урок 8/12 · [Підготовка](dash.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

У папці проєкту виконай `python step_08_kpi.py`.

## Крок 8. KPI-картки і стилі { #step-8 }

— На картці напишу «Ціна сьогодні».

— Коли востаннє передали дані? — запитала Анна.

Соломія глянула на дату під останньою точкою.

— Я ж сьогодні відкрила файл… А скільки коштує хліб сьогодні, я не знаю.

Анна розгорнула чек.

— Яку дату ти поставиш у звіт, якщо знайдеш його через тиждень?

— Ту, що надрукована на чеку. Біля ціни покажу дату спостереження.

— Так ми позначаємо **актуальність даних**.

Соломія повернулася до картки з кількістю ринків. Їй теж потрібна дата.

Марта Петрівна дивиться на лінії і каже: «Гарно, але скільки хліб коштує *зараз*? Мені на нараду треба число». Анна питає себе: «Які чотири числа Марта Петрівна прочитає за п'ять секунд — і чи можна порахувати їх з тієї самої вибірки, що й графік?»

Марті Петрівні потрібні **числа**, а не лише лінії: скільки коштує зараз, скільки додав рік, де найдорожче. Рахуємо їх у `data.py` — звичайна функція pandas, без Dash:

```python title="data.py — KPI"
def latest_by_market(prices: pd.DataFrame) -> pd.DataFrame:
    """Ціни на останню дату, від найдешевшого ринку до найдорожчого."""
    last = prices["date"].max()
    return prices[prices["date"] == last].sort_values("price")


def kpis(prices: pd.DataFrame) -> dict:
    """Чотири числа для карток: остання медіана, зміна за рік, найдорожчий ринок, к-сть ринків."""
    if prices.empty:
        return {}
    median = median_by_month(prices).set_index("date")["price"]
    last_date = median.index.max()
    year_ago = last_date - pd.DateOffset(years=1)
    change = None
    if year_ago in median.index:
        change = (median[last_date] / median[year_ago] - 1) * 100
    latest = latest_by_market(prices)
    top = latest.iloc[-1]
    return {
        "date": last_date,
        "median": float(median[last_date]),
        "change_pct": None if change is None else float(change),
        "top_market": top["market"],
        "top_price": float(top["price"]),
        "markets": int(latest["market"].nunique()),
    }
```

Картку малює `components.py` — це шматок layout, який повертає функція:

```python title="components.py"
"""Невеликі шматки інтерфейсу, які повторюються: KPI-картки."""
from dash import html

import data


def kpi_card(title: str, value: str, note: str, accent: bool = False) -> html.Div:
    return html.Div(className="kpi kpi-accent" if accent else "kpi", children=[
        html.Div(title, className="kpi-title"),
        html.Div(value, className="kpi-value"),
        html.Div(note, className="kpi-note"),
    ])


def kpi_cards(prices, unit: str) -> list:
    """Чотири картки з data.kpis(); якщо даних немає — одна картка-підказка."""
    k = data.kpis(prices)
    if not k:
        return [kpi_card("Немає даних", "—", "зміни товар або роки")]
    u = data.unit_label(unit)
    change = "—" if k["change_pct"] is None else f"{k['change_pct']:+.1f}%"
    return [
        kpi_card("Медіана по ринках", f"{k['median']:.2f} грн", f"за {u}, {k['date']:%m.%Y}"),
        kpi_card("За рік", change, "зміна медіани"),
        kpi_card("Найдорожче", k["top_market"], f"{k['top_price']:.2f} грн/{u}", accent=True),
        kpi_card("Ринків у даних", str(k["markets"]), "на останню дату"),
    ]
```

Один callback тепер має **два виходи** з тих самих відфільтрованих даних — графік і картки, — тож фільтр рахується один раз:

```python title="step_08_kpi.py — нове порівняно з кроком 7"
@app.callback(
    Output("trend", "figure"),
    Output("kpis", "children"),        # один callback — два виходи з тих самих даних
    Input("unit", "value"),
    Input("show", "n_clicks"),
    State("commodity", "value"),
    State("years", "value"),
)
def update_dashboard(unit, n_clicks, commodity, years):
    prices = data.select_prices(commodity, unit, years)
    return figures.trend_figure(prices, commodity, unit), kpi_cards(prices, unit)
```

Повний файл — [`step_08_kpi.py`](https://github.com/NikoriakViktor/data-science-visualization/blob/main/projects/dash_bread/step_08_kpi.py): layout той самий, що в кроці 7, але кожен блок отримав `className`, а над графіком з'явився `html.Div(id="kpis", className="kpis")`.

**Стилі.** Dash автоматично підключає всі `.css` і `.js` з теки `assets/` поруч із застосунком — без `<link>` і без зовнішніх CDN. Класи з CSS вмикаються через `className=` у компонентах:

```css title="assets/style.css"
/* Dash підключає всі .css з теки assets/ автоматично — без <link> і без CDN. */
:root {
  --accent: #eb6834;
  --text: #2f2e2b;
  --muted: #6b6a66;
  --line: #e3e2de;
  --bg: #faf9f7;
  /* змінні Dash 4: акцентний колір вкладок, слайдера й меню */
  --Dash-Fill-Interactive-Strong: var(--accent);
}

body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
}

.page { max-width: 1180px; margin: 0 auto; padding: 16px 24px 32px; }

.header { display: flex; align-items: baseline; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
.header h1 { font-size: 24px; margin: 8px 0; }
.nav a { margin-left: 16px; color: var(--muted); text-decoration: none; font-weight: 600; }
.nav a:hover { color: var(--accent); }

.controls {
  display: flex; gap: 16px; align-items: flex-end; flex-wrap: wrap;
  background: #fff; border: 1px solid var(--line); border-radius: 8px; padding: 12px 16px; margin: 12px 0;
}
.control { min-width: 140px; }
.control-wide { flex: 1 1 260px; }
.control label { display: block; font-size: 13px; color: var(--muted); margin-bottom: 4px; }

.button {
  background: var(--accent); color: #fff; border: 0; border-radius: 6px;
  padding: 9px 20px; font-weight: 600; cursor: pointer;
}
.button:hover { filter: brightness(0.95); }

.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin: 12px 0; }
.kpi { background: #fff; border: 1px solid var(--line); border-radius: 8px; padding: 12px 16px; }
.kpi-accent { border-left: 4px solid var(--accent); }
.kpi-title { font-size: 13px; color: var(--muted); }
.kpi-value { font-size: 26px; font-weight: 700; margin: 4px 0; }
.kpi-accent .kpi-value { color: #b84a1c; }
.kpi-note { font-size: 13px; color: var(--muted); }

.lead { max-width: 760px; }
.note { color: var(--muted); font-size: 14px; }
.footer { margin-top: 24px; color: var(--muted); font-size: 13px; }
```

`--Dash-Fill-Interactive-Strong` — змінна CSS, якою Dash 4 фарбує активну вкладку, слайдер і вибраний пункт меню (за замовчуванням — фіолетовий). Перевизначили її — і весь інтерфейс узяв помаранчевий акцент книги.

![Крок 8: панель фільтрів у білій картці, кнопка «Показати», чотири KPI — 55.82 грн, +19.6%, Khmelnytskiy (помаранчева рамка), 22 ринки — і графік динаміки](img/dash_step_08_kpi.png)

Третя відповідь: **найдорожчий хліб — у Хмельницькому, 73,35 грн/кг, при медіані 55,82**; за рік медіана зросла на 19,6%.

!!! warning "`assets/` діє на всі застосунки в теці"
    Тека `assets/` прив'язана до теки, де лежить файл із `Dash(__name__)`, а не до конкретного кроку. Тому у клонованому репозиторії стилі (світле тло, шрифт) видно вже в кроках 1–7: усі `step_*.py` лежать поруч з `assets/`. Якщо застосунок у підтеці, а стилі не підхопились — перевір, чи `assets/` лежить поруч саме з тим файлом, що створює `Dash`.

---

**Перевір самостійно.** Порівняй ціну на картці з останньою точкою графіка. З’ясуй, яку дату треба показати поруч із числом, якщо дані надходять із затримкою.

← [7. Ланцюжок callbacks і залежні фільтри Dash](dash_07_chain.md) · [9. Вкладки й спільні дані в dcc.Store](dash_09_store.md) →
