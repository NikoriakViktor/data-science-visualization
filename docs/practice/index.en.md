# Data Science Practice in Python: 173 Exercises, Solutions

**In short.** Here are 173 data analysis exercises in 31 short notebooks. You write the answer in a cell, run the check under it, and it says what is wrong. The solution is hidden next to it. If you start from zero, take the pandas exercises: all the others rely on them.

The five practice sections cover pandas, Matplotlib, Seaborn and Plotly, real datasets and DuckDB. Each notebook includes a worked example and exercises. Bring the skills together in the [capstone](../08_capstone.ipynb) and see how Anna and Solomiia’s story ends in the [epilogue](../epilogue.md).

## Seven steps from a hunch to a test

Try [the first exercise](01_pandas/01_series_dataframe.ipynb) with two notes. One lists Lviv at UAH 50 and Kyiv at UAH 60. The other lists Kyiv at UAH 60 and Lviv at UAH 50. Cover the city names.

1. **Assumption.** Compare the first rows. How much more does bread cost in Lviv?
2. **Counterexample.** Uncover the names. Find both Lviv prices.
3. **Aporia.** How did the same notes give you both +10 and 0? Before writing code, try to explain both numbers.
4. **Hint.** What moved with each price when Taras rearranged the rows?
5. **Discovery.** Connect the pairs in pencil. Turn one note upside down. Did the pairs change?
6. **Naming.** When city names form the Series index, pandas calls this *alignment by label*.
7. **Transfer.** Replace Kyiv with Odesa on the second note. Which change can you still calculate? What will `NaN` mean for the other cities?

In the next warm-up, try asking the fourth question yourself. If your first guess was right, find an example where it would fail.

How a task works:

1. An empty cell with `...` is for your answer.
2. The check cell below it prints “✅ Correct” or explains what is wrong.
3. The solution is hidden under “Solution”. Open it after you have tried.

Each notebook works on its own: in Colab, the first cell downloads the book's data. The Colab button is at the top of each page, and the links back to the book are at the start and at the end of the notebook.

| Chapter | Notebooks | Tasks |
|---|---|---|
| [pandas: the basics](01_pandas/index.md) | 7 | 41 |
| [Matplotlib](02_matplotlib/index.md) | 5 | 26 |
| [Seaborn and Plotly](03_seaborn_plotly/index.md) | 5 | 27 |
| [Real data](04_real_datasets/index.md) | 7 | 42 |
| [DuckDB and the data lake](05_duckdb/index.md) | 7 | 37 |
| **Total** | **31** | **173** |

## Next

Start with [pandas: the basics](01_pandas/index.md), the notebooks for Chapter 1: all the later tasks build on `read_csv`, filters and `groupby` from there. The last notebook of each part leads to the practice for the next chapter.
