# Exposure ledger

What was looked at before the seal, so the evaluation cohort stays unseen.

| Date | Data | Windows (UTC, 15 min) | Used for |
|---|---|---|---|
| 2026-12-01 | Snowset slice, 1,000,000 rows | whole slice profiled for time span and warehouse count only (no allocation run) | FEASIBILITY.md |
| 2026-12-01 | same | 2018-02-21 21:00, 2018-02-22 21:00 | baseline, common scaling |
| 2026-12-01 | same | 2018-02-21 21:00, 2018-02-22 21:00, 2018-02-23 21:00 | discriminating-power check, both scalings |

No window on 2018-02-24 or later has been run through any allocator. The evaluation cohort is drawn only from 2018-02-24 onward.
