# Seaborn і Plotly: 27 задач із розв'язками

**[Почни із сюжетної розминки](https://nikoriak.dev/data-science-visualization/practice/03_seaborn_plotly/02_heatmaps/)** Світла клітинка на теплокарті переконала Анну, що зв’язку немає. Соломія намалювала точки. Чому ж тоді кожному відхиленню від плану відповідає точний штраф?

**Коротко.** Це 27 задач у п'яти ноутбуках. Перші три – про Seaborn: розподіли, кореляції й пари змінних. Останні два – про Plotly: інтерактивні графіки та їх налаштування. Кожна задача перевіряє себе сама й має розв'язок.

Короткі ноутбуки до [розділу 3](../../03_seaborn_plotly.ipynb): у кожному — нагадування, приклад на даних розділу і 5–6 завдань з автоматичною перевіркою та прихованим розв'язком. Відкривай у Colab кнопкою або читай тут.

- [Розподіли: boxplot, violinplot, histplot](01_distributions.ipynb) — квартилі, розкид і форма розподілу цін: `sns.boxplot`, `sns.violinplot`, `sns.histplot`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/03_seaborn_plotly/01_distributions.ipynb)
- [Кореляції і heatmap](02_heatmaps.ipynb) — матриця кореляцій, найслабші й найсильніші пари, сезонна таблиця «рік × місяць» у `sns.heatmap`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/03_seaborn_plotly/02_heatmaps.ipynb)
- [Pairplot](03_pairplot.ipynb) — `sns.pairplot` з `hue`, кореляція з курсом по епохах, рівні проти змін. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/03_seaborn_plotly/03_pairplot.ipynb)
- [Інтерактивні графіки в Plotly Express](04_plotly_express.ipynb) — `px.line`, `px.scatter`, `px.bar`; що лежить у `fig.data` і `fig.layout`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/03_seaborn_plotly/04_plotly_express.ipynb)
- [Налаштування Plotly: hover, facet, layout](05_plotly_layout.ipynb) — RangeSlider, `hovermode`, `hovertemplate`, `facet_col`, `add_vline`, `make_subplots`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/03_seaborn_plotly/05_plotly_layout.ipynb)

## Далі

Зошити йдуть від простого до складного, тож почни з першого — [Розподіли: boxplot, violinplot, histplot](01_distributions.ipynb). Після останнього — [практика до розділу 4](../04_real_datasets/index.md).
