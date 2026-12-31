# Дані до частини «Аналіз даних з pandas»

Файли завантажено у вересні 2026 року з відкритих джерел, перелічених нижче. Виняток — `donations_synthetic.csv`: це **навчальні, вигадані дані**, їх створив скрипт книги.

| Файл | Джерело | Що всередині |
|---|---|---|
| `wfp_food_prices_ukr.csv` | HDX, WFP — Ukraine: Food Prices | 112 259 цін, 2014-03 — 2026-08; «National Average» лише 2014–2017, далі — регіональні ринки |
| `wfp_markets_ukr.csv` | HDX, WFP | довідник 268 ринків WFP (`market_id`, область, координати); у файлі цін з них є 27 ринків + National Average |
| `exchange-rates_ukr.csv` | HDX, FAO — Exchange rates | курс UAH/USD по місяцях, 1990-01 — 2026-01 (дві серії FAO: `Local` і `Standard local currency units per USD`) |
| `external-debt_ukr.csv` | HDX, Світовий банк | 59 показників зовнішнього боргу, 1989–2024 |
| `poverty_ukr.csv` | HDX, Світовий банк | 21 показник бідності й соціальних умов, 1992–2020 |
| `global-market-monitor.csv` | HDX, WFP — Global Market Monitor | зміни цін основних продуктів у 81 країні, 2020-10 — 2026-01 |
| `climate-change_ukr.csv` | HDX, Світовий банк | 48 показників (населення, земля, енергетика), 1960–2025 |
| `ukraine-daily-port-activity-data-and-shipment-estimates.csv` | HDX | щоденні заходи суден і оцінки імпорту/експорту по 16 портах, 2019-01 — 2026-03-27 |
| `wfp_food_prices_global_2026.csv` | HDX, WFP | 245 288 цін у 71 країні, 2026 |
| `101-serednomisiachna-…-pr.csv` / `…-p.xlsx` | data.gov.ua, Держстат | середньомісячна номінальна зарплата за регіонами, 2000–2018, грн; CSV у **cp1251**, `…` — немає даних, `х` — не рахувався |
| `donations_synthetic.csv` | **вигадані дані**, скрипт [`tools/make_donations.py`](../tools/make_donations.py) | 13 151 пожертва у фонд «Хлібний кошик», 2023-01 — 2026-08. Один рядок — одна пожертва. Справжніх донорів, пожертв чи компаній тут немає |

### Колонки `donations_synthetic.csv`

| Колонка | Що означає |
|---|---|
| `date` | день пожертви |
| `donor_id` | вигаданий номер донора; той самий номер — той самий донор |
| `donor_type` | `person` (людина) або `company` (компанія) |
| `method` | `card` (картка), `bank transfer` (переказ), `monthly card` (щомісячне списання з картки) |
| `campaign` | на що дали: `food kits` (продуктові набори), `bread` (хліб), `fuel` (пальне), `where needed most` (де потрібніше) |
| `amount` | сума, грн |

Скрипт має сталий seed, тому щоразу створює той самий файл: `python tools/make_donations.py`.

Ліцензії й умови використання — на сторінках відповідних датасетів HDX (https://data.humdata.org/group/ukr) і data.gov.ua.
