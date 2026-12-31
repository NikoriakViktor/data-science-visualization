# Statistics in Python in 15 lessons

“I have three answers,” Solomiia said, laying her notes out in front of Anna. “Bread got cheaper. There’s a queue at the bakery. The second message works better.”

“Which one would you sign?”

Solomiia reached for a pen. Each slip had a number on it. None had a question.

Try reconstructing the questions with Solomiia. Each example below runs independently in plain Python. Follow the links for full lessons with data and charts.

## Statistics and uncertainty

“On Monday a kilo cost 30 and 50 hryvnias. On Tuesday I only have 32. The mean fell from 40 to 32.”

“Thirty and thirty-two are from my bakery,” Taras said. “Bread got more expensive there.”

“How can it fall by eight and rise by two? I don’t even know what happened at the second bakery on Tuesday.”

Anna slid Taras’s two receipts towards her.

**Before running the code**, decide which prices belong on the same row.

```python
monday = {"A": 30, "B": 50}
tuesday = {"A": 32}
shared = monday.keys() & tuesday.keys()
changes = {shop: tuesday[shop] - monday[shop] for shop in shared}
print(changes)
assert changes == {"A": 2}
```

“I have both prices for one bakery. Up two hryvnias there. I’ll ask about the other one first.”

“That’s a **paired comparison**,” Anna said.

Taras was already dialling when Solomiia put her hand over his.

“What if she says 48? Up two at the first bakery, down two at the second. Zero mean change, yet both had to rewrite their price tags.”

**Check her conclusion.** Add the second bakery’s price. What information disappears if you keep only the mean?

- [1. Descriptive Statistics](01a_statistics.ipynb)
- [2. Prices at the same markets](01a_markets.ipynb)
- [3. Sampling and Uncertainty](01b_sampling.ipynb)
- [4. Probability and Distributions](01c_probability.ipynb)
- [5. Confidence Intervals](01d_confidence.ipynb)
- [6. Central Limit Theorem](01e_clt.ipynb)

## Hypotheses and causality

“Four out of ten waited over ten minutes. I’ll calculate how often we get exactly four.”

“If five had to wait, would you stop calling the bakery?”

“I’d call even sooner… Why did I just throw that case away?”

Anna laid out cards numbered zero through ten. Solomiia took the four and every card to its right.

In this practice model each wait is independent and the probability of a delay is 0.1. We decided in advance to test only for an increase in delays.

```python
from math import comb

def tail(k):
    return sum(comb(10, i) * 0.1**i * 0.9**(10-i)
               for i in range(k, 11))

print(f"{tail(4):.2%}", f"{tail(3):.2%}")
assert tail(4) < 0.05 < tail(3)
```

“Now I’ve counted every case from four to ten. Under our model that’s about 1.28%.”

“That gives us the **one-sided p-value**.”

Solomiia turned the slip over. If someone had logged a wait twice, she’d first recover the actual group size.

**Change one detail.** All ten records are genuine, but one person waited exactly ten minutes instead of eleven. Three delays remain. At a 5% threshold, 7.02% no longer warrants rejecting the null hypothesis. What does that leave unresolved about the queue?

- [7. p-value](01f_p_value.ipynb)
- [8. Type I and Type II Errors](01g_errors.ipynb)
- [9. Statistical and Practical Significance](01h_significance.ipynb)
- [10. Correlation and Causation](01i_causality.ipynb)
- [11. Simpson’s Paradox](01j_simpson.ipynb)

## A/B tests and method selection

“Five more families replied in group B. I’d order the second message.”

“What if thirty families got the first message and fifty got the second?”

“Then everyone receiving the first replied… Without group sizes I can’t even tell which rate is higher.”

Anna handed her the delivery log. Families had been randomly assigned, 50 per group. The metric was the share of invited families who replied on time.

```python
def gap(a, n_a, b, n_b):
    return 100 * (b / n_b - a / n_a)

print(round(gap(30, 50, 35, 50)), round(gap(30, 30, 35, 50)))
assert round(gap(30, 50, 35, 50)) == 10
assert round(gap(30, 30, 35, 50)) == -30
```

“The log gives 70% versus 60%. A ten-point gap. In your example B trails by thirty.”

“That’s a **difference in proportions expressed in percentage points**. What will you sign now?”

“That B had a higher response rate in our experiment. Before recommending it across the fund, I need to assess uncertainty and agree on what gain would justify the cost.”

**Try it yourself.** A courier made 60 calls to 50 families, including ten repeat calls. Which denominator belongs in a report on families? Which one belongs in a report on successful calls?

- [12. A/B Testing](01k_ab_test.ipynb)
- [13. Sample Size and Power](01l_power.ipynb)
- [14. Bootstrap](01m_bootstrap.ipynb)
- [15. Choosing a Statistical Test](01n_tests.ipynb)

[Choosing a test](reference/statistical_tests.md)
