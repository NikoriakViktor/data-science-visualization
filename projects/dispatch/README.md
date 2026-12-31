# Кому ще телефонувати? / Who still needs a call?

Навчальний приклад для розділів 5b, Streamlit і Dash. Обидві версії працюють з одним вигаданим журналом. Для вправи «Млин» та «Школа» позначають дві умовні громади з однією зупинкою в кожній. Усі години за Києвом.

A small companion to Chapter 5b and the two dashboard tutorials. Mill and School represent two fictional communities with one stop each. Both apps use the same local dataset and Kyiv time. Choose EN in the page header for English.

## Запуск / Run

Python 3.10+. У цій папці у віртуальному середовищі / From this folder in a virtual environment

```bash
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

В іншому терміналі в тій самій папці / In another terminal in the same folder

```bash
python dash_app.py
```

[Streamlit](http://localhost:8501) · [Dash](http://127.0.0.1:8050)

## Перевірка / Check

```bash
python -m pip install pytest
python -m pytest -q test_report.py
```

| Дата / Date | Час / Cutoff | Громада / Community | Підтверджено / Confirmed | Доставлено за журналом на 11:00 / Delivered as of 11:00 |
|---|---|---|---:|---:|
| 2026-11-03 | 10:00 | Усі / All | 8 | 16 |
| 2026-11-03 | 10:00 | Школа / School | 0 | 4 |
| 2026-11-03 | 10:03 | Школа / School | 4 | 4 |
| 2026-11-03 | 11:00 | Усі / All | 24 | 24 |

За 4 листопада файл відсутній. Список дзвінків доступний лише для підтверджень на момент рішення. Зміни часу та громади нічого не надсилають.

The November 4 log is missing. Only the confirmed view shows who needed a call at the decision time. Changing the filters never sends a message.
