# How to assess the capstone

Anna handed Solomiia a blank score sheet.

“What if I guessed the right price?”

“I’d give you a different reserve and ask you to defend it again.”

[Open the assignment](../08_capstone.ipynb) · [Defence and working code](../08a_defence.ipynb) · [Price ceiling and defence](../08b_budget.ipynb)

## What to submit

Submit one notebook that runs from top to bottom, one chart with a text summary and a one-minute briefing. To test yourself, close the walkthrough and ask someone to change one assumption.

| Stage | What earns points | Max |
|---|---|---:|
| Inputs | Units and keys, 5. Duplicate log, 5. Halt on conflicting lots, 5. | 15 |
| Matching | Product and month checks, 5. DuckDB query, 10. Weight reconciliation, 5. Coverage by market and weight, 5. | 25 |
| Budget | Signed changes, 5. Remaining reserve, 5. Threshold and adjacent kopiyka, 10. Scenario without transferable savings, 5. | 25 |
| Chart | Period and units, 5. Common zero, 5. Visible missing value, 5. Monochrome legibility and text conclusion, 5. | 20 |
| Defence | Action and decision threshold, 5. Limits of the conclusion, 5. Rerun, versions, checksums and row order test, 5. | 15 |

**Rehearse with the numbers hidden.** Say whom to call, what to ask and which answer would trigger a budget review. Have the listener [repeat the decision](board_brief.md#retell). Check the unit and whether the limit itself is acceptable.

## Rehearse in pairs

One person opens the chart and has [one minute to speak](../07b_research.ipynb). The other plays the accountant. After the first answer the accountant changes **one assumption**. Before rerunning the analysis, the speaker predicts what will change and what will stay the same.

| Question from the audience | What to listen for |
|---|---|
| Why aren’t we calling the market with the longest bar? | Can the speaker distinguish a known cost change from a missing price that could change the decision? |
| Savings can’t be transferred. Which row can we no longer subtract? | Point to the negative change. Recalculate the balance and ceiling. Lot weights and July’s price should stay the same. |
| The reserve exactly covers the known changes. Does that leave us with no money for the last market? | Explain what July’s budget already covers. Check the ceiling and one kopiyka above it. |
| The supplier gave us today’s price. Can we close the August report? | Show where you’ll record the call date, unit and source. Explain what remains unknown. |

**Final check.** Swap roles. Ask the listener to write down the supplier question and the condition that changes the decision without prompting. If they wrote only a number, add the unit, period and reserve policy to the slide. Assess these answers within the existing 15 points for the defence.

## Questions for a second defence

- If two markets lack prices, is there a unique price threshold without further assumptions? Write an inequality with two unknowns.
- If a supplier quotes a price for 600 grams, how will you compare it with the per-kilo limit without rounding too soon?
- If delivery becomes an extra charge, which part of the calculation changes?

## Data

[WFP price extract](https://github.com/NikoriakViktor/data-science-visualization/blob/main/data/capstone/rye.csv) · [Practice plan](https://github.com/NikoriakViktor/data-science-visualization/blob/main/data/capstone/plan.csv). Both files are embedded in the notebooks too. The plan uses a semicolon delimiter.
