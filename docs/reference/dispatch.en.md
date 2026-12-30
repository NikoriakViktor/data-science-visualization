# Before and after dispatch

“I printed what we had at ten,” Taras said.

“What happened by ten, or what we’d heard about by ten?” Solomiia asked.

## Before dispatch

Match each approved request to an independent loading record. If a request travels in multiple vans, assign each batch its own ID first.

| Question | Check | If it fails |
|---|---|---|
| Is everything present? | Missing, unexpected or duplicate IDs and required fields | Identify the records and source |
| Where is the load going? | Van, stop and quantity per request | Hold affected trips, inspect the load and rescan |
| Has receipt been confirmed? | Separate confirmation from the recipient | Mark as awaiting confirmation and assign a caller |

[The two-van exercise](../05a_quality.ipynb) covers a case where both the grand total and the totals by stop agree.

## When saving the report

- Name the metric, date, time zone and cut-off rule. Distinguish event time from recording time.
- Keep an input snapshot, parameters, code version, dependencies and expected output. Give each correction its own folder.
- Rerun in a clean environment. Match IDs, units and totals. Restrict access to real request archives and use fictional records in public examples.

**Check yourself.** The driver unloaded at 09:58. Confirmation arrived at 10:07. Which report for 10:00 includes the trip?

The revised report on actual deliveries includes it. The list of confirmed deliveries saved at 10:00 still excludes it. [Recreate both reports in Python](../05b_replay.ipynb).
