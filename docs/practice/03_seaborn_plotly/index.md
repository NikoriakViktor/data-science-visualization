# Seaborn і Plotly: 27 задач із розв'язками

**[Почни із сюжетної розминки](https://nikoriak.dev/data-science-visualization/practice/03_seaborn_plotly/02_heatmaps/)** Світла клітинка на теплокарті переконала Анну, що зв’язку немає. Соломія намалювала точки. Чому ж тоді кожному відхиленню від плану відповідає точний штраф?

**Коротко.** Це 27 задач у п'яти ноутбуках. Перші три – про Seaborn: розподіли, кореляції й пари змінних. Останні два – про Plotly: інтерактивні графіки та їх налаштування. Кожна задача перевіряє себе сама й має розв'язок.

Короткі ноутбуки до [розділу 3](../../03_seaborn_plotly.ipynb): у кожному — нагадування, приклад на даних розділу і 5–6 завдань з автоматичною перевіркою та прихованим розв'язком. Відкривай у Colab кнопкою або читай тут.

- [Розподіли: boxplot, violinplot, histplot](01_distributions.ipynb) — квартилі, розкид і форма розподілу цін: `sns.boxplot`, `sns.violinplot`, `sns.histplot`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/03_seaborn_plotly/01_distributions.ipynb)
- [Кореляції і heatmap](02_heatmaps.ipynb) — матриця кореляцій, найслабші й найсильніші пари, сезонна таблиця «рік × місяць» у `sns.heatmap`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/03_seaborn_plotly/02_heatmaps.ipynb)
- [Pairplot](03_pairplot.ipynb) — `sns.pairplot` з `hue`, кореляція з курсом по епохах, рівні проти змін. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/03_seaborn_plotly/03_pairplot.ipynb)
- [Інтерактивні графіки в Plotly Express](04_plotly_express.ipynb) — `px.line`, `px.scatter`, `px.bar`; що лежить у `fig.data` і `fig.layout`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/03_seaborn_plotly/04_plotly_express.ipynb)
- [Налаштування Plotly: hover, facet, layout](05_plotly_layout.ipynb) — RangeSlider, `hovermode`, `hovertemplate`, `facet_col`, `add_vline`, `make_subplots`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/03_seaborn_plotly/05_plotly_layout.ipynb)

## Куди зникли чотири пари?

— Я скрізь підписала «73 місяці», — сказала Соломія. — Курс же є за всі місяці.

Анна попросила її вивести `yoy.count()`. Навпроти олії стояло 69.

— Але ж у таблиці цін на олію всього два пропуски. Не розумію, звідки ще два. Які місяці я загубила?

— Прикрий пальцем травень 2021-го. З чим порівняєш травень 2022-го?

— З тим, що я закрила… І сам травень 2021-го з попереднім роком теж не порівняю! Один пропуск може зачепити два порівняння.

— А для кореляції нам потрібні обидві зміни за той самий місяць. Такі спостереження називають повними парами.

Після розрахунку `yoy` у розділі 3 знайди місяці, які випали для олії. Потім перевір припущення Соломії для молока. Чи збігаються самі місяці, якщо кількість однакова?

```python
rate, oil, milk = "Курс", "Олія", "Молоко"
changes = yoy.loc[yoy[rate].notna()]
missing = {}
for product in (oil, milk):
    pairs = changes[[rate, product]].dropna()
    missing[product] = changes.index.difference(pairs.index)
    print(product, len(pairs), list(missing[product]))
    assert len(changes) == 73 and len(pairs) == 69
print(missing[oil].equals(missing[milk]))
```

— У молока випали чотири місяці поспіль, від жовтня 2025-го до січня 2026-го, — сказала Соломія. — А в олії двічі випали грудень і січень. Якщо Уляна захоче порівняти обидва товари за ті самі місяці, залишу тільки спільні.

Скільки таких місяців залишиться? Спочатку порахуй за списками, потім перевір через `len(changes[[oil, milk]].dropna())`.

## Далі

Зошити йдуть від простого до складного, тож почни з першого — [Розподіли: boxplot, violinplot, histplot](01_distributions.ipynb). Після останнього — [практика до розділу 4](../04_real_datasets/index.md).
