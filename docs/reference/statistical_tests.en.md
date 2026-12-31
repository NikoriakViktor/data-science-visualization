# Choosing a statistical test

[From medians to A/B tests — three self-checks](../statistics_guide.md)

“I’ve got two columns,” Taras said. “Which test?”

“If I swap two people in the second column, will I ruin your data?” Solomiia asked.

Start with one sentence. **Who are we comparing, what are we measuring and what difference would change the decision?** If you measured the same person twice, keep their ID. Equal row counts alone don’t create pairs.

## Four notes from the bakery

Taras copied four numbers into the report and lost their labels. Solomiia covered the right column with her hand. Try it yourself. What would you repeat to check each number?

| Note | What we repeat and what we count |
|---|---|
| [1 in 4](../01c_probability.ipynb) | Shuffle 12 cards and draw three distinct cards each time. What fraction of trios include 7A? |
| [At least 95%](../01d_confidence.ipynb) | Fix the number of households that ran short. Build an interval for each trio. How many intervals contain the true count? Repeat for each possible count. |
| [0.6 minutes](../01e_clt.ipynb) | Simulate 100 independent visits each time and record one mean. This is the standard deviation of those means in the model with two possible waiting times. |
| [About 1.28%](../01f_p_value.ipynb) | Simulate groups of 10 independent visits, each with a 10% chance of a long wait. What fraction of groups have four or more long waits? |

**Change one condition.** Taras recorded four long waits. All four people stood in the same queue waiting for the same tray. Can he keep 1.28% in the report?

<details><summary>Solomiia’s answer</summary>

Four people did wait. But only one tray was delayed. I’ll keep all four records, give them the same batch ID and find out how many separate delays there were. Before choosing a new test we need to decide what counts as an independent trial.

</details>

## From question to method

| What we compare | How the data were collected | Where to start |
|---|---|---|
| Mean wait | Same drivers under both conditions | Paired t-test on differences, `stats.ttest_rel(a, b)` |
| Mean wait | Two independent groups of drivers | Welch’s t-test, `stats.ttest_ind(a, b, equal_var=False)` |
| On-time rate | Two yes/no results per driver | McNemar’s test, exact version for few switches |
| Reply rate | Two independent groups of households | [Two-proportion z-test](../01k_ab_test.ipynb), Fisher’s exact test for small expected counts in a 2 × 2 table |
| Which direction prices move more often | Matched pairs of prices | [Sign test](../01h_significance.ipynb) for nonzero differences. Count and report ties as well |

In these examples import `stats` with `from scipy import stats`. For small samples in t-tests, consider whether approximate normality is plausible. For pairs look at the **differences**, for independent groups look within each group. Check extremes and data provenance. Switching to a sign test changes the question because the size of the saving in minutes disappears.

## Four sentences before sign-off

Marta Petrivna handed Solomiia a draft. “I have one minute. Which words would you cross out?” Try it yourself first. Keep the part of each sentence you can defend.

1. [The bell](../01g_errors.ipynb). “Three of ten visits involved long waits. No alarm, so the risk hasn’t risen.”
2. [The order](../01h_significance.ipynb). “Members were cheaper in all ten pairs. Now we know where to buy 20,000 loaves at the lowest total cost.”
3. [The delivery](../01i_causality.ipynb). “In community F, 60 households reported shortages and now 25 do. The parcels helped 35 households.”
4. [The schedule](../01j_simpson.ipynb). “On-time arrivals rose from 54% to 76%. Drivers in both regions became more punctual.”

<details><summary>Solomiia’s edits</summary>

1. Three delays fall below the threshold of four. Missing a real increase is a Type II error. Raising the alarm when the risk is still 10% is a Type I error. To identify an error we need to know the true risk.
2. The sign test uses the direction of the differences. For this order we need the two current quotes. A gap of 12 kopiykas per loaf saves 2,400 UAH before delivery. At 1,800 UAH per trip, one trip saves 600 UAH overall and two cost an extra 1,200 UAH.
3. There were 35 fewer households reporting shortages. We don’t know how many would have reported shortages that same Friday without the extra parcels.
4. North fell from 90% to 80%, South from 50% to 40%. North now accounts for 90 trips out of every hundred, up from 10. With the old mix and the new regional rates, 44 out of 100 would have arrived on time.

</details>

**Your turn.** Next week the trips are split equally and the regional rates stay at 80% and 40%. How many of a hundred arrive by noon? Is that enough evidence to scrap the new schedule?

<details><summary>Check the calculation</summary>

North gets 40 of 50 there on time and South gets 20 of 50. That makes 60. The overall rate fell from 76% to 60% with no change in either regional rate. To assess the effect of the schedule we need to compare similar trips under different schedules.

</details>

## Solomiia plans the next shift

“Could I bring you the plan before we have any numbers this time?” Solomiia asked.

Anna handed her a blank form. Try filling it in before Solomiia does.

| Decision | What will you write down before starting? |
|---|---|
| [Two messages](../01k_ab_test.ipynb) | A mother and daughter have separate phones and share one parcel. How many times do they enter the draw? |
| [Power and sample size](../01l_power.ipynb) | There are 800 households. We need to free up 15 minutes per 100 households. Each call takes three minutes. With a 60% baseline reply rate, will 400 per message give us 80% power? |
| [Bootstrap](../01m_bootstrap.ipynb) | Twelve lunches produced thirteen receipts. One lunch had separate receipts for soup and the main course. How many amounts will you draw with replacement in one resample? |
| [Choosing a test](../01n_tests.ipynb) | The same drivers tried both windows. At first we recorded minutes, then only “on time” or “late”. Does the test change? |

<details><summary>Compare your plan with Solomiia’s</summary>

1. One draw per household. Choose one contact before allocation. In each group count the proportion of households that confirm delivery or suggest another time by nine. Call anyone who hasn’t replied.
2. Fifteen minutes means five calls. We now care about a rise from 60% to 65%. With a two-sided test at the 5% significance level, 400 households per group give about 31% power. For 80% power the approximate formula gives **1,471 households per group**. Count everyone assigned, including those who don’t reply.
3. Add the two receipts for the same lunch. Draw 12 times with replacement from the 12 amounts and record one mean. Ten thousand repetitions give ten thousand means. We still observed only twelve lunches.
4. For the mean time difference under the lesson’s assumptions, use a paired t-test. For two yes/no outcomes per driver, use McNemar’s test. Count switches in both directions. With few switches use the exact version.

</details>

“If the director says tomorrow that saving fifteen minutes instead of thirty is enough, why would you need **more** people?” Taras asked.

Solomiia drew two scales in the margin. She marked 60 and 70 on one, 60 and 65 on the other.

“Because now I want the same chance of spotting a difference as small as this.”

## When the table isn’t enough

One driver logged 30 trips and another logged two. Do we have 32 independent observations about drivers?

We have two drivers. If the typical driver is our target, the first shouldn’t automatically carry fifteen times the weight. Clarify whether the decision concerns a driver, trip or shift. Repeated observations within groups require accounting for dependence. Two independent people give very little information about all drivers.

**Before testing**, set the main metric, direction of the test, significance level, [sample size](../01l_power.ipynb) and stopping rule. Choose the method before looking at p-values.

**For the report**, record the estimated difference with units, an uncertainty interval, assumptions and decision. To estimate uncertainty around a mean, consider [bootstrapping](../01m_bootstrap.ipynb). For paired data resample whole pairs.

[Work through the two-window example](../01n_tests.ipynb)
