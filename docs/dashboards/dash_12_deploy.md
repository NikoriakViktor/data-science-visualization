# Публікація Dash на Render і запуск у Docker

Урок 12/12 · [Підготовка](dash.md#setup) · [Код проєкту](https://github.com/NikoriakViktor/data-science-visualization/tree/main/projects/dash_bread)

У папці проєкту виконай `python app.py`.

## Крок 12. Деплой { #step-12 }

Марта Петрівна питає: «А можна посилання, щоб я відкрила це з телефона перед рейсом?» Анна питає себе: «Чим сервер, що працює в мене в терміналі, відрізняється від сервера, якому можна довірити інтернет?»

`python app.py` — сервер для розробки: один процес, `debug=True`, не для інтернету. На сервері Dash запускають через **gunicorn** — WSGI-сервер із кількома процесами-воркерами. Йому потрібен Flask-об'єкт, тому в `app.py` є рядок `server = app.server`:

```bash
gunicorn app:server --bind 0.0.0.0:8050 --workers 2
```

`app:server` означає «модуль `app.py`, змінна `server`». Кожен воркер — окремий процес зі своєю копією даних: два воркери — два DataFrame у пам'яті (таблиця цін займає ~9 МБ, тож це не проблема; на гігабайтних даних — уже проблема). gunicorn працює на Linux і macOS; на Windows перевіряй через `python app.py` або в WSL.

### Безкоштовний запуск на Render { #render-free }

— Я закрию ноутбук. У вас карта залишиться?

— Дай мені посилання. Перевіримо з телефона.

Для навчального показу достатньо одного сервісу на плані `Free`. У репозиторії є [готовий Blueprint](https://github.com/NikoriakViktor/data-science-visualization/blob/main/projects/dash_bread/render.yaml). Це опис середовища і команд для Render. Скористайся **одним** із двох способів, щоб не створити два сервіси.

1. Зроби fork репозиторію книги у своєму GitHub. Переконайся, що потрібна гілка містить `projects/dash_bread/render.yaml` та обидва CSV у `data/`.
2. У [Render Dashboard](https://dashboard.render.com/) обери **New → Blueprint**, підключи fork і вибери гілку. У **Blueprint Path** вкажи `projects/dash_bread/render.yaml`. Шлях рахується від кореня репозиторію.
3. Перевір, що створюється один Web Service на плані **Free**. За потреби зміни назву сервісу в YAML. Застосуй конфігурацію, дочекайся статусу Live і скопіюй видану адресу `onrender.com`.
4. Відкрий адресу з `/map` у приватному вікні телефона. Зміни місяць, відкрий Київ, звір обидві ціни. Якщо відкривається лише заголовок, перевір журнали сервісу і відповіді `/_dash-update-component`.

За [умовами Free](https://render.com/docs/free) вебсервіс засинає після 15 хвилин без вхідного трафіку. Перше відкриття може зайняти близько хвилини. 750 безкоштовних годин на календарний місяць спільні для робочого простору. Є окремі ліміти збірки й трафіку. Для заняття відкрий сторінку заздалегідь. Локальні зміни файлів не зберігаються гарантовано, тому оновлюй CSV через репозиторій. Дивись [Blueprints](https://render.com/docs/infrastructure-as-code) і [формат YAML](https://render.com/docs/blueprint-spec).

#### Альтернатива. Налаштувати Web Service вручну

Застосунок читає `data/` з кореня репозиторію, тож хостинг має бачити весь репозиторій, а не лише теку `projects/dash_bread`. Що потрібно від репозиторію: `projects/dash_bread/` (код, `requirements.txt`), `data/wfp_food_prices_ukr.csv` і `data/exchange-rates_ukr.csv`.

1. Запуш репозиторій (свій fork книги) на GitHub.
2. На [render.com](https://render.com) → **New → Web Service** → обери репозиторій.
3. Заповни поля (назви полів в інтерфейсі Render можуть трохи відрізнятися):

    | Поле | Значення |
    |---|---|
    | Language | `Python 3` |
    | Root Directory | порожньо (корінь репозиторію — щоб було видно `data/`) |
    | Build Command | `pip install -r projects/dash_bread/requirements.txt` |
    | Start Command | `gunicorn --chdir projects/dash_bread app:server --bind 0.0.0.0:$PORT --workers 1 --threads 2 --timeout 90 --no-control-socket` |
    | Instance Type | `Free` |

4. **Create Web Service**. Render збере застосунок і дасть адресу вигляду `https://<назва>.onrender.com`.

`--chdir projects/dash_bread` — gunicorn перейде в теку застосунку, щоб `import app`, `pages/` і `assets/` знайшлися; значення змінної середовища `PORT` Render підставляє сам. Безкоштовний сервіс засинає, коли довго немає запитів, і перший запит після паузи відповідає повільно — для демо Марті Петрівні це нормально, для щоденної роботи — ні.

Перевір команду запуску локально з **кореня** репозиторію — так само, як її виконає Render:

```bash
gunicorn --chdir projects/dash_bread app:server --bind 127.0.0.1:8050
```

### Docker

Той самий застосунок у контейнері — для будь-якого хостингу, що приймає Docker-образи. Образ збирається з **кореня** репозиторію, бо `data/` лежить вище за `projects/dash_bread`:

```dockerfile title="projects/dash_bread/Dockerfile"
# Збирати з КОРЕНЯ репозиторію, щоб у контекст потрапила тека data/:
#   docker build -f projects/dash_bread/Dockerfile -t dash-bread .
#   docker run --rm -p 8050:8050 dash-bread
FROM python:3.12-slim

WORKDIR /app
COPY projects/dash_bread/requirements.txt projects/dash_bread/requirements.txt
RUN pip install --no-cache-dir -r projects/dash_bread/requirements.txt

# лише два CSV, які читає застосунок, а не всю теку data/ (у ній є файл на 32 МБ)
COPY data/wfp_food_prices_ukr.csv data/exchange-rates_ukr.csv data/
COPY projects/dash_bread projects/dash_bread

WORKDIR /app/projects/dash_bread
ENV PORT=8050
EXPOSE 8050
CMD ["sh", "-c", "gunicorn app:server --bind 0.0.0.0:${PORT} --workers 2"]
```

```bash
docker build -f projects/dash_bread/Dockerfile -t dash-bread .
docker run --rm -p 8050:8050 dash-bread       # → http://127.0.0.1:8050
```

Усередині контейнера `find_data_dir()` іде вгору від `/app/projects/dash_bread/data.py` і знаходить `/app/data` — та сама логіка, що й на твоєму комп'ютері.

### Що перевірити перед показом

- [ ] `pytest tests -q` — зелений;
- [ ] `gunicorn app:server` стартує, `GET /` і `GET /_dash-layout` повертають 200;
- [ ] у браузері немає червоних помилок у консолі (F12 → Console);
- [ ] у `app.run(...)` для продакшну немає `debug=True` — gunicorn його й не викликає, бо `app.run` стоїть під `if __name__ == "__main__"`.

## Помилки та проблеми { #problems }

| Проблема | Причина | Виправлення |
|---|---|---|
| `ObsoleteAttributeException: app.run_server has been replaced by app.run` | код зі старого підручника, Dash 4 | `app.run(debug=True)` |
| `FileNotFoundError` на `read_csv("data/...")` | шлях відносно поточної теки терміналу | шукай `data/` від `__file__`, як `find_data_dir()` |
| графік не оновлюється, у браузері «ID not found in layout» | одруківка в `id` або компонент створюється пізніше іншим callback | виправ `id`; для динамічних компонентів — `suppress_callback_exceptions=True` |
| «Duplicate callback outputs» | два callbacks пишуть в одну властивість | один callback з кількома `Input`, `ctx.triggered_id`; або `allow_duplicate=True` |
| аргументи «переплутались» | порядок параметрів функції не збігається з порядком `Input`/`State` у декораторі | спершу всі `Input`, потім `State` — у тому самому порядку |
| кожен клік — секунди очікування | CSV читається в callback | читати один раз: `lru_cache` або на рівні модуля; у callback лише фільтр |
| дані «самі» змінились після кількох кліків | callback змінив DataFrame з кешу на місці | у callbacks лише `df[mask]`, `assign`, `groupby` — нові об'єкти |
| графік порожній одразу після старту | `prevent_initial_call=True`, а початкової `figure` немає | поклади фігуру в layout або прибери `prevent_initial_call` |
| акцентна лінія під сірими | `px.line` на понад 1000 рядках малює WebGL поверх SVG | `render_mode="svg"` |
| `add_vline` / `add_hline` не видно з `template="simple_white"` | у шаблоні `shapedefaults` має `line.width = 0`, лінії без явної товщини стають невидимими | явно задай `line_width=` (у `figures.py` — `line_width=1.5`) |
| «пилка» в січні на графіку курсу | річні рядки `Annual value` і друга серія FAO в `exchange-rates_ukr.csv` | фільтр за `Element` і `Months != "Annual value"` |
| `PageError: dash.register_page() must be called after app instantiation` | модуль сторінки імпортовано до `Dash(use_pages=True)` | спершу `import app`, потім сторінки |
| стилі не застосувались | `assets/` не поруч із файлом, що створює `Dash` | перенеси `assets/` або задай `assets_folder=` |
| `ElementClickInterceptedException` у `dash_duo` | варіант меню поза видимою частиною списку | ввести текст у `.dash-dropdown-search`, потім клікнути варіант |
| на Render «ModuleNotFoundError: No module named 'app'» | gunicorn стартує з кореня репозиторію | `gunicorn --chdir projects/dash_bread app:server ...` |

## Підсумок

| Поняття | Що запам'ятати |
|---|---|
| `Dash(__name__)`, `app.run(debug=True)` | сервер Flask + сторінка React; `debug` — гаряче перезавантаження й панель помилок |
| layout | дерево `html.*` і `dcc.*`; `id` — адреса для callbacks |
| дані | шлях від `__file__`, читання один раз (`lru_cache`), у callbacks — лише фільтр |
| фігура | Plotly Express + `update_traces`/`update_layout`/`add_annotation`; заголовок-висновок з даних |
| callback | `Output` ← функція ← `Input`; `State` читається, але не запускає |
| `prevent_initial_call`, `PreventUpdate` | не рахувати на старті; «нічого не змінюй» |
| ланцюжок | вихід одного callback — вхід іншого; Dash стежить за порядком сам |
| `dcc.Tabs`, `dcc.Store` | вкладка — ще один `Input`; `Store` — стан користувача в браузері |
| сторінки | `use_pages=True`, `register_page`, `page_container`, `@callback` у модулях |
| тести | callbacks — звичайні функції; `dash_duo` — один браузерний тест |
| деплой | `server = app.server`, `gunicorn app:server`, Render або Docker |

**Що далі:** Streamlit — інший підхід до того самого дашборду (скрипт перезапускається згори донизу замість callbacks), довідник — [«Streamlit»](../reference/streamlit.md); а щоб дані не жили в CSV — [DuckDB і data lake](../intro_duckdb.md). Наступна сторінка в меню — [Практика](../practice/index.md): короткі ноутбуки із задачами до розділів 1–5, якщо хочеш закріпити pandas, графіки й SQL на тих самих даних.

## 🧭 Перевір розуміння { #check }

Дашборд працює, і тепер питання ставлять ті, для кого його робили. Спробуй відповісти сам, перш ніж розгорнути відповідь.

**1. Тарас:** «Навіщо `State`? Чому не зробити все `Input` — хай графік оновлюється сам?»

??? success "Відповідь"

    `Input` запускає callback на кожну зміну, `State` лише читається в момент виклику. Зі слайдером як `Input` графік перераховувався б на кожен проміжний рік, а Марта Петрівна бачила б миготіння. У кроці 6 зміни меню й слайдера без кліку не дали жодного запиту до сервера — рахунок іде лише тоді, коли користувач сказав «Показати».

**2. Марта Петрівна:** «Чому в тебе медіана, а не середня ціна? Середню я хоч розумію».

??? success "Відповідь"

    Бо один ринок із дивною ціною тягне середню за собою. Для цукру у квітні 2022 Херсон з 64,69 грн/кг підняв середнє до 29,50, тоді як медіана лишилась 27,74 — ціна 20 інших ринків. Середня показала б подорожчання по всій країні, якого не було.

**3. Тарас:** «Чому вибір товару лежить у `dcc.Store`, а не в глобальній змінній? Змінна ж простіша».

??? success "Відповідь"

    У межах одного процесу обидва користувачі бачать ту саму глобальну змінну. Тарас вибрав олію, а вибір змінився й у Марти Петрівни. Кожен воркер gunicorn має власну копію змінної, тож наступний запит може потрапити до процесу з іншим значенням. `dcc.Store` зберігає вибір у браузері й передає його колбеку, який читає `data` через `Input` або `State`.

**4. Анна сама себе:** «Чому `update_trend` спрацював, хоча одиниця лишилась `KG`?»

??? success "Відповідь"

    Dash не порівнює старе й нове значення: якщо callback **записав** `unit.value`, усі, хто від нього залежить, запускаються. У браузері на зміну «Цукор» → «Рис» — два запити, і заголовок змінився на рис. Тому ланцюжок і працює: графік завжди отримує свіжий товар, навіть коли одиниця та сама.

**5. Марта Петрівна:** «Ти показала, що хліб дорожчає швидше за долар. Чому я маю вірити, що це не "підкручений" графік?»

??? success "Відповідь"

    Ціна й курс зведені до індексу (перший спільний місяць = 100) на одній осі — без другої осі, масштаб якої можна обрати так, щоб лінії збіглися або розійшлися. Числа на сторінці рахуються з даних (`price_vs_rate`), а тест `test_rate_page` стежить, щоб спільних місяців лишалось 86, — задвоєні місяці курсу (100 рядків замість 86) зламали б і графік, і тест.

## Практика { #practice }

Окремого практичного ноутбука до цього розділу немає: практика тут — змінити сам дашборд у `projects/dash_bread/`.

**Завдання.** Тарас пропонує: «Покажи ще, де хліб **найдешевший** — там я куплю на всі гроші фонду, а довезу туди, де найдорожчий». Додай п'яту KPI-картку «Найдешевше» на сторінку «Огляд». Для хліба першого ґатунку в кілограмах, усі роки, вона має показати **Dnipropetrovsk, 40.81 грн/кг** (серпень 2026).

??? tip "Підказка"

    `data.latest_by_market()` вже сортує ринки від найдешевшого до найдорожчого: найдорожчий — `latest.iloc[-1]`, отже найдешевший — `latest.iloc[0]`. Додай два ключі у словник `data.kpis()` і ще один `kpi_card(...)` у `components.kpi_cards()`; callbacks міняти не треба — вони вже повертають увесь список карток.

    Після зміни `pytest tests -q` покаже два червоні тести: `test_kpi_cards_values` і `test_step_08_one_callback_two_outputs` перевіряють, що карток рівно чотири. Це тести роблять свою роботу: онови в них очікування. Ми перевірили цей шлях: `home.update_kpis(...)` повертає п'яту картку `['Найдешевше', 'Dnipropetrovsk', '40.81 грн/кг']`.

## Маєвтика Сократа. Що змінилося на ринку? { #socratic-map }

— Учора ця точка була зелена, а сьогодні помаранчева. Подорожчало, — сказав Тарас.

— Ти перемкнув місяць, — нагадала Соломія. — Скільки було гривень?

— Припустімо, п’ятдесят.

— А медіана?

— П’ятдесят п’ять.

— Залиш ціну п’ятдесят. Яку медіану треба взяти, щоб точка змінила колір?

**Зупинись і назви число, перш ніж читати далі.**

— Сорок п’ять. Стривай. Я ще навіть не подивився на другу ціну.

— То що ти тепер перевіриш?

Тарас відкрив обидва місяці й виписав поруч назву ринку, одиницю і дві ціни. Потім повернувся до списку ринків.

— А якщо цього разу ціни надіслали зовсім інші міста?

Марта Петрівна затрималася біля дошки.

— О дев’ятій я погоджую закупівлю. Якщо ви ще не звірили ринки, що я побачу на екрані?

— Можу прибрати колір, — запропонував Тарас.

— І як я відрізню ринок, де ціна не змінилась, від того, звідки ви ще чекаєте відповідь?

**Спробуй написати обидва підписи.** У першому випадку маємо дві ціни по 50 гривень за кілограм. У другому відома тільки перша ціна.

— «Було 50, стало 50 грн/кг» і «Чекаємо другу ціну», — прочитав Тарас. — А в другому я ще поставлю час останнього дзвінка.

— Домовилися. Вранці почну з тих, кому треба передзвонити.

Соломія повернулася до Тарасового запитання про міста.

— Згадаймо [Миколаїв і медіану](../01a_statistics.ipynb). Що зробиш, якщо в липні й серпні по двадцять два ринки?

— Двадцять два й двадцять два… Я хотів сказати, що всі на місці. А якщо один зник, а інший додався?

Він виписав назви у два стовпці й з’єднав однакові.

— Для хліба першого ґатунку в серпні 2026-го маю всі 22 пари. А якщо таких ліній не буде зовсім, я зможу порівняти дві медіани. Як змінилася ціна хоча б на одному конкретному ринку, з них не довідаюся.

**Перевір у `projects/dash_bread`.** Для одного товару й одиниці порівняй множини назв. Потім заміни в одному списку одну назву вигаданою. Яка перевірка тепер помітить зміну?

```python
import data

quotes = data.select_prices(data.DEFAULT_COMMODITY, "KG", [2026, 2026])
july = set(quotes.loc[quotes.date.dt.month == 7, "market"])
august = set(quotes.loc[quotes.date.dt.month == 8, "market"])
print(len(july), len(august), len(july & august))
print(july - august, august - july)
```

— А пам’ятаєш нашу каву об одинадцятій? — запитав Тарас. — Давай у суботу знову. Цього разу без ноутбука.

— А як ти знатимеш, що я вже там?

— Я прийду о пів на одинадцяту.

Соломія сховала усмішку за горнятком.

Увечері з фронту прийшло голосове. Чотири секунди. Дзенькнула ложечка об металеве горнятко.

> **Максим**<br>
> Тепер моя черга. Чуєш?

Анна піднесла телефон ближче до чайника й натиснула запис.

## Документація { #docs }

- [Basic Callbacks](https://dash.plotly.com/basic-callbacks) — `Input`, `Output`, `State`, кілька виходів і початковий виклик callback.
- [Advanced Callbacks](https://dash.plotly.com/advanced-callbacks) — `PreventUpdate`, `no_update`, `prevent_initial_call`, `ctx.triggered_id` і як Dash впорядковує ланцюжки.
- [Sharing Data Between Callbacks](https://dash.plotly.com/sharing-data-between-callbacks) — чому не глобальні змінні і як працює `dcc.Store`.
- [Multi-Page Apps](https://dash.plotly.com/urls) — `use_pages=True`, `register_page`, `page_container`.
- [Dash Testing](https://dash.plotly.com/testing) — фікстура `dash_duo` і браузерні тести.
- [WebGL vs SVG](https://plotly.com/python/webgl-vs-svg/) — коли Plotly малює `scattergl` і чим це загрожує порядку трас.

### Інші джерела

- Dash: [документація](https://dash.plotly.com/), [dcc.Store](https://dash.plotly.com/dash-core-components/store), [External Resources (`assets/`)](https://dash.plotly.com/external-resources), [Deployment](https://dash.plotly.com/deployment)
- Plotly: [Plotly Express](https://plotly.com/python/plotly-express/), [Styling Plotly Express](https://plotly.com/python/styling-plotly-express/), [Hover text and formatting](https://plotly.com/python/hover-text-and-formatting/)
- Деплой: [gunicorn](https://gunicorn.org/), [Render — Deploy a Python web app](https://render.com/docs/deploy-flask)
- Сторітелінг: Cole Nussbaumer Knaflic, *Storytelling with Data: Let's Practice!* (Wiley, 2019)
- Дані: [HDX — Ukraine Food Prices (WFP)](https://data.humdata.org/dataset/wfp-food-prices-for-ukraine), [HDX — Ukraine](https://data.humdata.org/group/ukr); опис файлів — [`data/README.md`](https://github.com/NikoriakViktor/data-science-visualization/blob/main/data/README.md)

## Далі

[Етика даних. Я ж прибрала імена](../06_ethics.ipynb). Анна готує слайд для правління. Тарас упізнає родину, хоча не бачить жодного імені.

---

**Перевір самостійно.** Підготуй Dash до запуску через Gunicorn. Перевір, чи відкриваються карта й графіки за прямим посиланням після нового запуску.

← [11. Тести Dash для даних, callbacks та інтерфейсу](dash_11_tests.md) · [Етика даних](../06_ethics.ipynb) →
