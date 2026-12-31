# Before and after dispatch

“I printed what we had at ten,” Taras said.

“What happened by ten, or what we’d heard about by ten?” Solomiia asked.

## Before dispatch

Match each approved request to an independent loading record. If a request travels in multiple vans, assign each batch its own ID first.

| Question | Check | If it fails |
|---|---|---|
| Is everything present? | Missing, unexpected or duplicate IDs and required fields | Identify the records and source |
| Where is the load going? | Van, stop and quantity per request | Hold affected trips, inspect the load and rescan |
| Is the stop ready to receive the load? | Latest reply from each stop, its timestamp and agreed validity period | Contact the coordinator and identify the affected vans |
| Has receipt been confirmed? | Separate confirmation from the recipient | Mark as awaiting confirmation and assign a caller |

[The two-van exercise](../05a_quality.ipynb) covers a case where both the grand total and the totals by stop agree.

### At the warehouse at 08:35

“I refreshed the page,” Taras said. “Look, 08:35.”

“The school replied at 07:50. Did you refresh the page or speak to the coordinator?”

On this trip a reply is valid for up to and including 30 minutes. The mill confirmed at 08:24, the school at 07:50 and again at 08:38. Both vans carry parcels for both stops. Cover the last column and decide who needs a call.

| Check time | Age of mill reply | Age of school reply | Who to call |
|---|---:|---:|---|
| 08:35 | 11 min | 45 min | School about R2 and R4 |
| 08:38 | 14 min | 0 min | Neither, both replies are current |
| 08:55 if departure is delayed | 31 min | 17 min | Mill about R1 and R3 |

Don’t use the 08:38 reply to decide what to do at 08:35. If the file contains several replies, first keep only those available at decision time, then take the latest for each stop. A refusal supersedes an earlier acceptance.

## When saving the report

- Name the metric, date, time zone and cut-off rule. Distinguish event time from recording time.
- Keep an input snapshot, parameters, code version, dependencies and expected output. Give each correction its own folder.
- Rerun in a clean environment. Match IDs, units and totals. Restrict access to real request archives and use fictional records in public examples.

### Two times on the cover of a report

Marta Petrivna asked Solomiia to reconstruct the ten o’clock call list. Try making it from the table. The trip covered four requests, R1 through R4.

| Question for 3 November 2026, Kyiv time | Field and inclusive cutoff | Log snapshot | Included IDs | Parcels |
|---|---|---|---|---:|
| Confirmed by 10:00 | `recorded ≤ 10:00` | 10:00 | R1 | 8 |
| Delivered by 10:00 according to the updated log | `delivered ≤ 10:00` | 11:00 | R1, R2, R3 | 16 |
| Confirmed by 11:00 | `recorded ≤ 11:00` | 11:00 | R1, R2, R3, R4 | 24 |

“If I’d taken the second row, I’d only have called about R4 at ten,” Solomiia said. “But we were still waiting for R2 and R3 as well.”

Check the IDs when replaying a report. Two sets of requests can give the same total and different call lists.

**Check yourself.** The driver unloaded at 09:58. Confirmation arrived at 10:07. Which report for 10:00 includes the trip?

The revised report on actual deliveries includes it. The list of confirmed deliveries saved at 10:00 still excludes it. [Recreate the fund’s three reports in Python](../05b_replay.ipynb).
