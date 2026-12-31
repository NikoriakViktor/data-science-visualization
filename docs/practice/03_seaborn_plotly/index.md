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

## Сім завдань до уроків розділу 3

- [1. Шкала й вибір графіка](https://nikoriak.dev/data-science-visualization/03_seaborn_plotly/) — За два дні водій проїхав у середньому 60 км. Запиши дві різні пари відстаней із таким середнім. Чи відновиш пробіг за вівторок, збільшивши точку на тижневому графіку?
- [2. Boxplot і violinplot](https://nikoriak.dev/data-science-visualization/03_seaborn_02_distributions/) — Побудуй boxplot для молока в одній одиниці виміру. Вибери найдорожчий запис і порівняй його з цінами того самого місяця на інших ринках. Що треба з’ясувати перед вилученням запису?
- [3. Heatmap і кореляції](https://nikoriak.dev/data-science-visualization/03_seaborn_03_heatmap/) — Візьми дві послідовності цін, 10, 12, 14 і 7, 8, 9. Прочитай обидві у зворотному порядку. Що зміниться на лінійному графіку, а що в матриці кореляцій?
- [4. Pairplot і курс гривні](https://nikoriak.dev/data-science-visualization/03_seaborn_04_pairplot/) — Заміни хліб на олію. Порівняй зв’язок із курсом у кожній групі та за весь період. Напиши висновок, який не перетворює коефіцієнт на відсоток подорожчання.
- [5. Календар і дві монети](https://nikoriak.dev/data-science-visualization/03_seaborn_05_trends/) — До нового запуску обери номер однієї пари монет. Зміни початкове число генератора. Порівняй обрану пару з найсильнішою за модулем кореляцією серед тисячі. Про яку різницю у відборі слід сказати Уляні?
- [6. Інтерактивні графіки Plotly](https://nikoriak.dev/data-science-visualization/03_plotly_06_hover/) — Підготуй графік ціни молока для телефона й паперового звіту. Закрий підказку. Чи видно на папері потрібний місяць, ціну й одиницю? Додай один підпис і перевір знову.
- [7. Світові ціни й звіт для донорів](https://nikoriak.dev/data-science-visualization/03_plotly_07_world/) — Підніми поріг повноти з чотирьох років до п’яти. Скільки країн лишилося? Перевір, чи є серед них Україна. Якщо так, порівняй її показник і місце. Що саме змінилося у вибірці?
