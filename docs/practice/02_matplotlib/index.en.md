# Matplotlib Exercises: 26 Practice Tasks with Solutions

**[Try a story warm-up](https://nikoriak.dev/data-science-visualization/en/practice/02_matplotlib/01_line_plot/)** The chart shows a steady rise in sugar prices. Taras says he recorded nothing in February. “Who drew February, then?” Solomiia asked.

**In short.** These are 26 Matplotlib tasks in five notebooks. You draw a chart, and the check looks at the chart itself: axis labels, the number of lines, the height of bars. Start with the line plot and finish by saving a ready page to a file.

Short Colab notebooks for [Chapter 2](../../02_matplotlib.ipynb). Each one has a quick reminder, one example on real WFP and FAO data, and tasks with automatic checks and a hidden solution. The checks look at the chart object itself (`ax.lines`, `ax.patches`, titles, labels), not at the picture.

1. [Line plot](01_line_plot.ipynb) — prices by year, the look of a line, the legend, the "2019 = 100" index, a title that states the conclusion. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/02_matplotlib/01_line_plot.en.ipynb)
2. [Bar chart](02_bar_chart.ipynb) — horizontal bars with an accent, grouped "before / after 2022" bars, stacked bars for the food set. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/02_matplotlib/02_bar_chart.en.ipynb)
3. [Histogram](03_histogram.ipynb) — outliers in Taras's table, `where()`, mean and median, `density=True`, skewness. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/02_matplotlib/03_histogram.en.ipynb)
4. [Figure, Axes and subplots](04_subplots.ipynb) — `plt.subplots` grids, a 2×2 page, `sharex`, correlation, `GridSpec`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/02_matplotlib/04_subplots.en.ipynb)
5. [Colors, styles, annotations and saving](05_styles_annotate_save.ipynb) — format strings, an accent color, `plt.style.context`, `ax.annotate`, `fig.savefig`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/02_matplotlib/05_styles_annotate_save.en.ipynb)

## What's next

The notebooks go from simple to harder, so start with the first one — [Line plot](01_line_plot.ipynb). After the last one, go to the [practice for Chapter 3](../03_seaborn_plotly/index.md).
