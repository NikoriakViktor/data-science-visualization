# Analysis patterns: seven questions for your data

**In short.** A pattern is a question that comes back again and again: to prices, to donations, to ports. Here are seven of them. Each has its own page: first the idea in plain words, then code on several different files, a chart and the place where the first answer is wrong.

The pandas commands from [Chapter 1](../01_pandas_foundation.ipynb) tell you **how** to calculate. These pages help you decide **what** to calculate and **what to compare it with**.

| What you want to know | Pattern | What we check it on |
|---|---|---|
| Is it a change or just the season? | [The same month last year](01_same_month.ipynb) | donations, potatoes, ports, bread |
| What is growing faster when the numbers differ in size? | [A common start](02_common_start.ipynb) | the foundation's campaigns, beef and buckwheat, the harvest |
| Did it grow by itself or with everything else? | [Share of the whole](03_share.ipynb) | donations, ports, foods that went up |
| Who comes first in each group? | [The top in each group](04_top_in_group.ipynb) | campaigns, regions, years |
| What is going on when the numbers jump every day? | [The moving average](05_moving_average.ipynb) | donations, carrots, the port |
| How much so far, and how many are enough? | [The running total](06_running_total.ipynb) | donors, a food kit, year against year |
| Where do you draw the line? | [Levels](07_levels.ipynb) | donors, bread, port days |

It is better to read the pages in order, but each one works on its own too. The donations in the examples are made up for study; the prices, ports and harvest are real.

## One question, several patterns

Patterns do not compete, they complete one another. Take the sentence “we are getting more donations” and put each question to it:

1. More than in the same month last year?
2. Growing faster than the other campaigns?
3. Taking a larger share, or is there simply more of everything?
4. More in every campaign or only in one?
5. Is it one day or a whole week?
6. Is it many people or one large donor?
7. How much is “more”? Where is the border?

If the sentence has stood up to all seven, you can take it to Marta Petrivna.

Start with the first one: [The same month last year](01_same_month.ipynb).

## Before the board meeting

Solomiia has prices for the same loaf at three shops. The first charges 30 UAH, the second 30 and the third 60. Anna has already written “Customers pay 40 UAH on average.”

**Before reading on**, imagine ten loaves were sold that day. One shop sold eight, the others one each. Which shop would have to sell eight to make the average price per loaf sold as high as possible?

<details><summary>What Solomiia changed in the headline</summary>

If eight loaves sold at 60 UAH each, the average price per loaf sold was 54 UAH. If the first shop sold eight, it was 33 UAH. The price tags stayed the same.

“I know where forty came from,” Solomiia said. “We counted each price tag once. We don’t know how many loaves sold at each price.”

She wrote “Average listed price across three shops” and asked for the number of loaves sold at each.

</details>

Follow the story in [Who does the average describe?](../01a_statistics.ipynb) and [Who could we never have called?](../01b_sampling.ipynb).
