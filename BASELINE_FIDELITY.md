# Baseline fidelity

Written 2026-12-01 before the baseline ran. Results are appended under Verdict.

## Reported

- Figure 6(e) of the Karma paper (OSDI 2023, Section 5.1): fairness as min over users of welfare divided by max over users of welfare, 100 users, 900 one-second quanta, fair share 10 slices, capacity 1000 slices, alpha 0.5, initial credits 900,000. Read off the bar chart: strict about 0.15, max-min about 0.25, Karma about 0.67. Text: under max-min the best-off user gets 4x the worst-off; under Karma 1.5x.
- Usage (Section 5.1 text and Figure 8(a)): Karma and max-min about 95%, strict about 60% (read off the chart).
- The authors release no outputs, logs or demand traces for these figures, so there is nothing to replay. This baseline is the smallest run that can show the reported ordering, on a development slice only.

## Ours

- Allocators: the authors' simulator at commit 7312070 (`Allocator`, `MaxMinAllocator`, `StaticAllocator`), unmodified, imported from the shared cache. Shared slices = 100 x (1 - 0.5) x 10 = 500 via `public_blocks`. The simulator gives free credits by redistributing the shared pool's earnings equally each quantum (`inflation` 0), not as a flat (1 - alpha) x f per quantum as Algorithm 1 states. Kept as released.
- Data: the first 1,000,000 rows of the Snowset main CSV (about 1.4% of about 70 million queries), streamed, not the full trace. These rows span all 14 days and 734 warehouses, so each window sees only a sample of each warehouse's queries.
- Users: warehouses (`warehouseId`), since the main CSV has no customer column. The paper says customers.
- Demand derivation (ours; the authors' script is not released): per-second sum of `memoryUsed` over the warehouse's running queries, then one common scale so mean demand over users and quanta is 10 slices, rounded up. This is the largest fidelity risk.
- Development slice: 3 planned hour-aligned 15-minute windows on 2018-02-21 to 2018-02-23 (UTC), 100 warehouses drawn with seed 0 from those active. The evaluation cohort in PROTOCOL.md uses only later days.

## Tolerance

Stated before running:

- Ordering (pass condition): fairness strict < max-min < Karma in at least 2 of 3 development windows.
- Karma fairness within 0.67 +/- 0.20 in the mean over the 3 windows; max-min within 0.25 +/- 0.20; strict within 0.15 +/- 0.15. Wide bands because our demand derivation differs from the paper's.
- Usage: Karma and max-min within 5 percentage points of each other; strict lower than both.
- Outside the absolute bands but with the ordering held: recorded as a level discrepancy from the demand derivation, and the extension proceeds on relative comparisons only. Ordering not held: the extension design is changed before the seal.

## Verdict

Run 2026-12-01, `scripts/run_baseline.py` through `prt heavy`, label actual local execution. Output `results/baseline/dev-baseline.json`, log `results/baseline/dev-baseline.log`.

- Only 2 of the 3 planned windows ran: `window_starts` stopped at 2018-02-23 00:00, so the 2018-02-23 21:00 window was left out by a range bug in our code. The tolerance is read against 2 windows.
- Fairness, common scaling (strict, max-min, Karma): 2018-02-21 21:00: 0.0063, 0.2764, 0.2004. 2018-02-22 21:00: 0.0118, 0.3211, 0.3972. The power-check run added 2018-02-23 21:00: 0.0089, 0.2085, 0.2199 (`results/baseline/dev-power-check.log`).
- Usage: Karma and max-min equal in every window (0.6737 and 0.7926); strict 0.0424 and 0.0541.
- Against tolerance: the full ordering strict < max-min < Karma held in 1 of 2 baseline windows (2 of 3 counting the power-check window). Karma mean fairness 0.30 is outside 0.67 +/- 0.20; max-min mean 0.30 is inside 0.25 +/- 0.20; strict 0.009 is inside 0.15 +/- 0.15. Usage is 67% to 79%, not about 95%, and strict usage is about 5%, not about 60%.
- Decision: outside tolerance. Strict usage near 5% shows that our common scaling leaves most warehouses far below the fair share while a few dominate, so the demand mix is more skewed than the paper's. The ordering condition failed, so per the tolerance rule the extension design was changed before the seal: it now tests whether Karma's advantage depends on equal average demand (per-user scaling against common scaling), which the power check showed Karma beats max-min in 3 of 3 windows under per-user scaling. Absolute fairness levels are not compared with the paper.
