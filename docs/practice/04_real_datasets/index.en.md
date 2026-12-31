# Data Analysis Practice in Python: 42 Tasks on Real Data

**[Try a story warm-up](https://nikoriak.dev/data-science-visualization/en/practice/04_real_datasets/01_read_formats/)** “Taras sent one column again.” Anna opened the attachment in a text editor. Solomiia blushed and deleted “again” from her draft. What separates the fields?

**In short.** These are 42 tasks on real files: official salaries, food prices, the work of ports. First the file has to be read correctly and cleaned, and only then you calculate. If pandas is still new to you, start with its basics.

Short notebooks for the chapter [“Chapter 4. Cleaning Real Data”](../../04_real_datasets.ipynb). Each one has a quick reminder, an example on real data, and tasks with an automatic check and a hidden solution. Each notebook works on its own, also in Colab.

- [CSV from Excel: separators and encoding](01_read_formats.ipynb): open a CSV with `;`, a decimal comma, `day.month.year` dates and a space between thousands; find the encoding. <a href="https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/04_real_datasets/01_read_formats.en.ipynb" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>
- [Data cleaning: melt and types](02_salary_cleaning.ipynb): parse the file of the State Statistics Service of Ukraine by hand: a wide table → `melt` → `to_numeric`, missing values, the Excel version. <a href="https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/04_real_datasets/02_salary_cleaning.en.ipynb" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>
- [Looking at a table and filtering](03_explore_filters.ipynb): look through a table with `info`/`value_counts`, use masks, `isin`, `between`, `query` with `@`, `assign`. <a href="https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/04_real_datasets/03_explore_filters.en.ipynb" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>
- [Grouping: agg, transform, rank](04_groupby.ipynb): named `agg`, `transform`, `rank`, grouping by two keys. <a href="https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/04_real_datasets/04_groupby.en.ipynb" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>
- [merge: keys and traps](05_merge.ipynb): `merge`, `how`, `indicator`, `validate`, “bread for a salary” by region. <a href="https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/04_real_datasets/05_merge.en.ipynb" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>
- [pivot, pivot_table and melt](06_reshape.ipynb): `pivot`, `pivot_table`, `melt` on World Bank and WFP data. <a href="https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/04_real_datasets/06_reshape.en.ipynb" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>
- [Time zones and a large CSV](07_ports_big_file.ipynb): dates with the UTC time zone, `sort_index` and slices, `resample`, `usecols`, `dtype`, `chunksize`. <a href="https://colab.research.google.com/github/NikoriakViktor/data-science-visualization/blob/main/docs/practice/04_real_datasets/07_ports_big_file.en.ipynb" target="_parent"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open In Colab"/></a>

## Did sugar get cheaper as Ukraine moved up the ranking?

Taras put two of Solomiia’s notes side by side. Fourth place in January, second in August.

“Would a dollar have bought me more in August, then?”

Before running the code, write down what you need to know to answer him. Remember why `world` has no date column. In the Chapter 4 notebook, after the cell defining `WORLD`, read the file again. Include the date and keep only retail prices for a kilogram of sugar.

```python
quotes = pd.read_csv(WORLD, usecols=[
    "date", "countryiso3", "commodity", "unit", "pricetype", "usdprice"
], parse_dates=["date"])
quotes = quotes.query("commodity == 'Sugar' and unit == 'KG' and pricetype == 'Retail'")
months = ["2026-01", "2026-08"]
prices = (quotes.assign(month=quotes["date"].dt.strftime("%Y-%m"))
          .pivot_table(index="countryiso3", columns="month",
                       values="usdprice", aggfunc="median")[months])
print(prices.count(), prices.loc["UKR"], prices.rank(method="min").loc["UKR"])
```

Keep only countries with prices in both months. Predict what will happen to Ukraine’s January rank if you exclude countries without August prices **before** ranking January. Check your prediction.

```python
paired = prices.dropna()
assert prices.count().tolist() == [37, 17]
assert prices.rank(method="min").loc["UKR"].tolist() == [4, 2]
assert len(paired) == 16
assert paired.rank(method="min").loc["UKR"].tolist() == [2, 2]
print((1 / paired.loc["UKR"]).round(2))
```

“At the median price, a dollar would buy about 1.52 kg in January and 1.47 kg in August,” Solomiia said. “I can’t tell you how much you’d get at your own shop.”

Taras pulled a receipt out of his wallet.

“How about now?”

What’s still missing if the receipt is from August? Does keeping the same 16 countries guarantee the same shops reported prices in both months?

## Next

The notebooks go from simple to harder, so start with the first one: [CSV from Excel: separators and encoding](01_read_formats.ipynb). After the last one comes the [practice for chapter 5](../05_duckdb/index.md).

## Ten tasks for the lessons in chapter 4

- [1. Data cleaning in pandas in 10 lessons. CSV from Excel](https://nikoriak.dev/data-science-visualization/en/04_real_datasets/) — Four prices cover two cities and two months. Replace the last pair with the first. Which city and month must you ask about even though every price is filled in?
- [2. Ukrainian salary data in pandas. cp1251, melt and missing values](https://nikoriak.dev/data-science-visualization/en/04_real_02_salary/) — In a copy, replace one digit in a wage with a letter. Find the new missing value after conversion and show the original text.
- [3. How to check WFP food prices in pandas before analysis](https://nikoriak.dev/data-science-visualization/en/04_real_03_prices/) — Oil costs 72 UAH for 900 ml or 78 UAH per litre. Pick the cheaper litre. What conclusion must you withdraw if the first bottle’s volume is unknown?
- [4. Filtering data in pandas with masks, loc and query](https://nikoriak.dev/data-science-visualization/en/04_real_04_filters/) — Select retail prices for a kilogram of sugar in two ways. Compare the row indices returned by the mask and query.
- [5. pandas groupby. How agg, transform and rank work](https://nikoriak.dev/data-science-visualization/en/04_real_05_groupby/) — Three drivers made 2, 4 and 9 trips. Add each driver’s deviation from the mean. What should the deviations sum to?
- [6. pandas merge. How to avoid duplicates and lost rows](https://nikoriak.dev/data-science-visualization/en/04_real_06_merge/) — Duplicate a market ID in a copy of the directory. Check whether validate stops the join before you total the prices.
- [7. Purchasing power in Ukraine. Comparing wages and bread prices](https://nikoriak.dev/data-science-visualization/en/04_real_07_bread/) — You have twelve prices in year one and only December in year two. Which two months can you compare? Label the result so nobody reads it as a change in annual means.
- [8. pandas pivot, pivot_table and melt with World Bank and WFP data](https://nikoriak.dev/data-science-visualization/en/04_real_08_pivot/) — Swap two distinct values of one indicator across years. Check the row count and then the keyed values. Which check caught the swap?
- [9. Time series in pandas. UTC, resample and Ukrainian ports](https://nikoriak.dev/data-science-visualization/en/04_real_09_ports/) — A port reports zero calls one day and sends no record the next. Build a two-day calendar. What evidence would justify writing two zeros?
- [10. Large CSV files in pandas. How to verify and defend a report](https://nikoriak.dev/data-science-visualization/en/04_real_10_report/) — A donor asks whether a family can afford the whole basket. Write one sentence about sugar, state its limits and request the missing household data.
