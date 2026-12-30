# Choosing a statistical test

“I’ve got two columns,” Taras said. “Which test?”

“If I swap two people in the second column, will I ruin your data?” Solomiia asked.

Start with one sentence. **Who are we comparing, what are we measuring and what difference would change the decision?** If you measured the same person twice, keep their ID. Equal row counts alone don’t create pairs.

## From question to method

| What we compare | How the data were collected | Where to start |
|---|---|---|
| Mean wait | Same drivers under both conditions | Paired t-test on differences, `stats.ttest_rel(a, b)` |
| Mean wait | Two independent groups of drivers | Welch’s t-test, `stats.ttest_ind(a, b, equal_var=False)` |
| On-time rate | Two yes/no results per driver | McNemar’s test, exact version for few switches |
| Reply rate | Two independent groups of households | [Two-proportion z-test](../01k_ab_test.ipynb), Fisher’s exact test for small expected counts in a 2 × 2 table |
| Which direction prices move more often | Matched pairs of prices | [Sign test](../01h_significance.ipynb) for nonzero differences. Count and report ties as well |

In these examples import `stats` with `from scipy import stats`. For small samples in t-tests, consider whether approximate normality is plausible. For pairs look at the **differences**, for independent groups look within each group. Check extremes and data provenance. Switching to a sign test changes the question because the size of the saving in minutes disappears.

## When the table isn’t enough

One driver logged 30 trips and another logged two. Do we have 32 independent observations about drivers?

We have two drivers. If the typical driver is our target, the first shouldn’t automatically carry fifteen times the weight. Clarify whether the decision concerns a driver, trip or shift. Repeated observations within groups require accounting for dependence. Two independent people give very little information about all drivers.

**Before testing**, set the main metric, direction of the test, significance level, [sample size](../01l_power.ipynb) and stopping rule. Choose the method before looking at p-values.

**For the report**, record the estimated difference with units, an uncertainty interval, assumptions and decision. To estimate uncertainty around a mean, consider [bootstrapping](../01m_bootstrap.ipynb). For paired data resample whole pairs.

[Work through the two-window example](../01n_tests.ipynb)
