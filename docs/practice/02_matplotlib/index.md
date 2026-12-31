# Matplotlib практика: 26 задач на графіки в Python

**[Почни із сюжетної розминки](https://nikoriak.dev/data-science-visualization/practice/02_matplotlib/01_line_plot/)** На графіку цукор плавно дорожчає. Тарас каже, що в лютому ціну не записував. «Тоді хто намалював лютий?» — спитала Соломія.

**Коротко.** Це 26 задач з Matplotlib у п'яти ноутбуках. Ти будуєш графік, а перевірка дивиться на нього самого: підписи осей, кількість ліній, висоту стовпців. Починай з лінійного графіка, закінчиш збереженням готової сторінки у файл.

Короткі Colab-зошити до [розділу 2](../../02_matplotlib.ipynb): у кожному нагадування, один приклад на справжніх даних WFP і FAO та завдання з автоматичною перевіркою й прихованим розв'язком. Перевірки дивляться на сам об'єкт графіка (`ax.lines`, `ax.patches`, заголовки, підписи), а не на картинку.

1. [Лінійний графік](01_line_plot.ipynb) — ціни по роках, вигляд лінії, легенда, індекс «2019 = 100», заголовок-висновок. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/02_matplotlib/01_line_plot.ipynb)
2. [Стовпчаста діаграма](02_bar_chart.ipynb) — горизонтальні стовпці з акцентом, згруповані «до / після 2022», накопичені стовпці набору. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/02_matplotlib/02_bar_chart.ipynb)
3. [Гістограма](03_histogram.ipynb) — викиди в таблиці Тараса, `where()`, середнє й медіана, `density=True`, асиметрія. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/02_matplotlib/03_histogram.ipynb)
4. [Figure, Axes і subplots](04_subplots.ipynb) — сітки `plt.subplots`, сторінка 2×2, `sharex`, кореляція, `GridSpec`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/02_matplotlib/04_subplots.ipynb)
5. [Кольори, стилі, анотації й збереження](05_styles_annotate_save.ipynb) — формат-рядки, акцентний колір, `plt.style.context`, `ax.annotate`, `fig.savefig`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/02_matplotlib/05_styles_annotate_save.ipynb)

## Перед друком. Де поділися десять дзвінків?

Після [перевірки роздруківки](../../02a_visual_checks.ipynb) Соломія взяла іншу сторінку звіту. На зміні A залишилося 20 дзвінків, на B — 15. Тарас глянув на графік і вирішив, що роботи поменшало вдвічі.

Запусти приклад в окремій клітинці. Спершу поясни, чому Тарас так вирішив. Потім виправ **тільки один рядок** і повтори запуск. Збережи обидва числа та підписи.

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(5, 3), layout="constrained")
bars = ax.bar(["A", "B"], [20, 15], color="#005d86", width=0.55)
ax.bar_label(bars, padding=4)
ax.set_ylabel("Дзвінки до родин")
ax.set_ylim(10, 24)
plt.show()

bottom, top = ax.get_ylim()
assert [bar.get_height() for bar in bars] == [20, 15]
assert bottom == 0 and top >= 24, "Від якої позначки ти вимірюєш висоту?"
```

Перший запуск навмисно завершується помилкою перевірки. Що зміниться, якщо посунути край аркуша ще вище, до 14?

<details><summary>Відповідь Соломії</summary>

Від 10 видно 10 і 5 одиниць висоти, від 14 — 6 і 1. Я замінила рядок на `ax.set_ylim(0, 24)`. Тепер видно 20 і 15. На зміні B залишилося на п’ять дзвінків менше, тобто на 25 % менше відносно A. Як довго тривали розмови, з графіка невідомо.

</details>

## Далі

Зошити йдуть від простого до складного, тож почни з першого — [Лінійний графік](01_line_plot.ipynb). Після останнього — [практика до розділу 3](../03_seaborn_plotly/index.md).
