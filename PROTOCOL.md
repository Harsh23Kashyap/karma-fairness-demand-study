# Protocol: does Karma's fairness advantage depend on equal average demand?

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `prt seal`. Nothing in the evaluation cohort has been run.

## Question

On Snowset-derived demand, is the fairness gap between Karma and per-quantum max-min larger when every user has the same average demand than when users keep their relative sizes?

## Hypothesis

Karma's advantage comes from the equal-average-demand setting of its long-term fairness argument. The paired contrast C = D(per-user) minus D(common), where D = fairness(Karma) minus fairness(max-min), is at least 0.05.

## Data

Snowset main CSV, first 1,000,000 rows (sha256 in FEASIBILITY.md), users are warehouses, demand at second t is the summed `memoryUsed` of running queries, converted to slices by common or per-user scaling to mean 10 slices and rounded up (`src/karma_repro.py`).

## Evaluation cohort

Rule fixed now: candidate window starts are hour-aligned 15-minute windows at 15:00 and 21:00 UTC from 2018-02-24 through 2018-03-06, in time order. A window is eligible if at least 100 warehouses are active. The first 24 eligible windows form the cohort; window i uses seed i (its position among candidates) to draw its 100 warehouses. The same 100 warehouses are used for both scalings. The development slice (2018-02-21 to 2018-02-23, `results/exposure-ledger.md`) is excluded.

## Methods

The authors' simulator at commit 7312070, unmodified: `StaticAllocator`, `MaxMinAllocator`, `Allocator` with 1000 slices, 500 shared slices (alpha 0.5), 900,000 initial credits, default redistribution. 100 users, 900 quanta. Runner `scripts/run_extension.py`, which checks the seal and refuses to overwrite.

## Control

Per-quantum max-min fairness on the identical demand series, the strongest baseline in the paper with the same information. Strict partitioning is reported as a secondary reference.

## Primary endpoint

Mean of C over the 24 windows, with a 95% t interval. Numerical target: mean C at least 0.05 and interval lower bound above 0.

## Analysis plan

- Independent unit: one window (its 100 warehouses are drawn independently per window; warehouses may recur across windows, which is noted as a clustering caveat, not modelled).
- Minimum detectable effect and size: development SD of C was 0.080 over 3 windows. n = ((1.96 + 0.84) x 0.080 / 0.05)^2 = 20.3, so at least 21 windows give 80% power for C = 0.05 at two-sided 0.05, and the 95% half-width is about 0.034 at n = 21. We use 24 to absorb the SD estimate's uncertainty from 3 windows.
- Discordant-pair floor: a window is discordant when Karma beats max-min under one scaling and not the other. Fewer than 3 discordant windows out of 24 means the ordering claim rests on the interval alone and is stated so. The sign test (count of C > 0 out of 24) is reported regardless.
- Equivalence margin for a tie: 95% interval within plus or minus 0.03.
- Inconclusive: any interval that is neither above 0 with mean at least 0.05, nor within the tie margin, nor below 0.
- Seeds: as in Evaluation cohort; the allocators' fast paths are deterministic.

## Secondary measures

- Mechanism check: under per-user scaling, the fraction of windows where Karma's max over min ratio of per-user total allocation is below max-min's. Expected above 0.5.
- Fairness ordering strict < max-min < Karma per scaling, count of windows out of 24.
- Usage per scheme and scaling.

## Costs

Under 2 minutes of CPU, run through `prt heavy`. No network.

## Rerun tolerance

A clean rerun must reproduce every per-window metric exactly (the computation is deterministic); any difference above 1e-12 is a non-match.

## Failure handling

Fewer than 24 eligible windows: report the number reached and analyse those, labelled under-powered. Runner error: keep the log and progress file, write AMENDMENT-1.md, and rerun into a new run directory.

## Validation scope

Allocation metrics on a 1.4% query sample of Snowset with our own demand derivation. Says nothing about EC2 throughput or latency, nor about the paper's exact trace.

## Unrun

- The extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py results/extension-run-1`
- The analysis script for the primary endpoint is not yet written; it reads `results/extension-run-1/windows.json` and computes the mean, t interval and sign test of `contrast`.
- The 2018-02-23 21:00 development window was never run in the baseline script (range bug), only in the power check.
