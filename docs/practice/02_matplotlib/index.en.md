# Matplotlib Exercises: 26 Practice Tasks with Solutions

**[Try a story warm-up](https://nikoriak.dev/data-science-visualization/en/practice/02_matplotlib/01_line_plot/)** The chart shows a steady rise in sugar prices. Taras says he recorded nothing in February. “Who drew February, then?” Solomiia asked.

**In short.** These are 26 Matplotlib tasks in five notebooks. You draw a chart, and the check looks at the chart itself: axis labels, the number of lines, the height of bars. Start with the line plot and finish by saving a ready page to a file.

Short Colab notebooks for [Chapter 2](../../02_matplotlib.ipynb). Each one has a quick reminder, one example on real WFP and FAO data, and tasks with automatic checks and a hidden solution. The checks look at the chart object itself (`ax.lines`, `ax.patches`, titles, labels), not at the picture.

1. [Line plot](01_line_plot.ipynb) — prices by year, the look of a line, the legend, the "2019 = 100" index, a title that states the conclusion. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/02_matplotlib/01_line_plot.en.ipynb)
2. [Bar chart](02_bar_chart.ipynb) — horizontal bars with an accent, grouped "before / after 2022" bars, stacked bars for the food set. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/02_matplotlib/02_bar_chart.en.ipynb)
3. [Histogram](03_histogram.ipynb) — outliers in Taras's table, `where()`, mean and median, `density=True`, skewness. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/02_matplotlib/03_histogram.en.ipynb)
4. [Figure, Axes and subplots](04_subplots.ipynb) — `plt.subplots` grids, a 2×2 page, `sharex`, correlation, `GridSpec`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/02_matplotlib/04_subplots.en.ipynb)
5. [Colors, styles, annotations and saving](05_styles_annotate_save.ipynb) — format strings, an accent color, `plt.style.context`, `ax.annotate`, `fig.savefig`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/02_matplotlib/05_styles_annotate_save.en.ipynb)

## Before printing. Where did ten calls go?

After [checking the printout](../../02a_visual_checks.ipynb), Solomiia picked up another page of the report. Shift A had 20 calls left, B had 15. Taras glanced at the chart and thought the work had halved.

Run this example in a separate cell. First explain what led Taras to that conclusion. Then change **one line** and run it again. Keep both numbers and their labels.

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(5, 3), layout="constrained")
bars = ax.bar(["A", "B"], [20, 15], color="#005d86", width=0.55)
ax.bar_label(bars, padding=4)
ax.set_ylabel("Calls to households")
ax.set_ylim(10, 24)
plt.show()

bottom, top = ax.get_ylim()
assert [bar.get_height() for bar in bars] == [20, 15]
assert bottom == 0 and top >= 24, "Where does the visible height start?"
```

The first run deliberately fails the check. What would happen if you raised the lower edge to 14?

<details><summary>Solomiia’s answer</summary>

Starting at 10 leaves visible heights of 10 and 5. Starting at 14 leaves 6 and 1. I changed the line to `ax.set_ylim(0, 24)`. Now we see 20 and 15. Shift B had five fewer calls left, a 25% reduction relative to A. The chart can’t tell us how long the conversations took.

</details>

## What's next

The notebooks go from simple to harder, so start with the first one — [Line plot](01_line_plot.ipynb). After the last one, go to the [practice for Chapter 3](../03_seaborn_plotly/index.md).
