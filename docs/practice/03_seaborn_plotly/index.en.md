# Seaborn and Plotly Exercises: 27 Tasks with Solutions

**[Try a story warm-up](https://nikoriak.dev/data-science-visualization/en/practice/03_seaborn_plotly/02_heatmaps/)** A pale heatmap cell convinced Anna there was no relationship. Solomiia plotted the points. Why does each deviation still determine the penalty?

**In short.** These are 27 tasks in five notebooks. The first three are about Seaborn: distributions, correlations and pairs of variables. The last two are about Plotly: interactive charts and their settings. Every task checks itself and has a solution.

Short notebooks for [Chapter 3](../../03_seaborn_plotly.ipynb). Each one has a quick reminder, an example on the chapter's data, and 5–6 tasks with automatic checks and a hidden solution. Open them in Colab with the button, or read them here.

- [Distributions: boxplot, violinplot, histplot](01_distributions.ipynb) — quartiles, spread and shape of the price distribution: `sns.boxplot`, `sns.violinplot`, `sns.histplot`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/03_seaborn_plotly/01_distributions.en.ipynb)
- [Correlations and heatmap](02_heatmaps.ipynb) — the correlation matrix, the weakest and strongest pairs, a seasonal "year × month" table in `sns.heatmap`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/03_seaborn_plotly/02_heatmaps.en.ipynb)
- [Pairplot](03_pairplot.ipynb) — `sns.pairplot` with `hue`, correlation with the exchange rate by era, levels versus changes. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/03_seaborn_plotly/03_pairplot.en.ipynb)
- [Interactive charts in Plotly Express](04_plotly_express.ipynb) — `px.line`, `px.scatter`, `px.bar`; what is inside `fig.data` and `fig.layout`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/03_seaborn_plotly/04_plotly_express.en.ipynb)
- [Plotly settings: hover, facet, layout](05_plotly_layout.ipynb) — RangeSlider, `hovermode`, `hovertemplate`, `facet_col`, `add_vline`, `make_subplots`. [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/03_seaborn_plotly/05_plotly_layout.en.ipynb)

## Where did four pairs go?

“I put ‘73 months’ on every chart,” Solomiia said. “We have the exchange rate for every month.”

Anna asked her to print `yoy.count()`. The number beside oil was 69.

“But only two oil prices are missing. Where did the other two gaps come from? Which months did I lose?”

“Cover May 2021 with your finger. What will you compare May 2022 with?”

“The one I just covered… And I can’t compare May 2021 with the year before either! One gap can affect two comparisons.”

“And for the correlation we need both changes for the same month. We call those complete pairs.”

After computing `yoy` in Chapter 3, find the months lost for oil. Then test Solomiia’s idea on milk. If the counts match, do the missing months match too?

```python
rate, oil, milk = "Rate", "Oil", "Milk"
changes = yoy.loc[yoy[rate].notna()]
missing = {}
for product in (oil, milk):
    pairs = changes[[rate, product]].dropna()
    missing[product] = changes.index.difference(pairs.index)
    print(product, len(pairs), list(missing[product]))
    assert len(changes) == 73 and len(pairs) == 69
print(missing[oil].equals(missing[milk]))
```

“Milk lost four months in a row, October 2025 through January 2026,” Solomiia said. “Oil lost December and January twice. If Uliana wants to compare both products over the same months, I’ll keep only the months they share.”

How many months will that leave? Work it out from the lists first, then check with `len(changes[[oil, milk]].dropna())`.

## What's next

The notebooks go from simple to harder, so start with the first one — [Distributions: boxplot, violinplot, histplot](01_distributions.ipynb). After the last one, go to the [practice for Chapter 4](../04_real_datasets/index.md).
