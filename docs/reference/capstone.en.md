# How to assess the capstone

Anna handed Solomiia a blank score sheet.

“What if I guessed the right price?”

“I’d give you a different reserve and ask you to defend it again.”

[Open the assignment](../08_capstone.ipynb) · [Defence and working code](../08a_defence.ipynb)

## What to submit

Submit one notebook that runs from top to bottom, one chart with a text summary and a one-minute briefing. To test yourself, close the walkthrough and ask someone to change one assumption.

| Stage | What earns points | Max |
|---|---|---:|
| Inputs | Units and keys, 5. Duplicate log, 5. Halt on conflicting lots, 5. | 15 |
| Matching | Product and month checks, 5. DuckDB query, 10. Weight reconciliation, 5. Coverage by market and weight, 5. | 25 |
| Budget | Signed changes, 5. Remaining reserve, 5. Threshold and adjacent kopiyka, 10. Scenario without transferable savings, 5. | 25 |
| Chart | Period and units, 5. Common zero, 5. Visible missing value, 5. Monochrome legibility and text conclusion, 5. | 20 |
| Defence | Action and decision threshold, 5. Limits of the conclusion, 5. Rerun, versions, checksums and row order test, 5. | 15 |

## Questions for a second defence

- If two markets lack prices, is there a unique price threshold without further assumptions? Write an inequality with two unknowns.
- If a supplier quotes a price for 600 grams, how will you compare it with the per-kilo limit without rounding too soon?
- If delivery becomes an extra charge, which part of the calculation changes?

## Data

[WFP price extract](https://github.com/NikoriakViktor/data-science-visualization/blob/main/data/capstone/rye.csv) · [Practice plan](https://github.com/NikoriakViktor/data-science-visualization/blob/main/data/capstone/plan.csv). Both files are embedded in the notebooks too. The plan uses a semicolon delimiter.
