# Findings: does Karma's fairness edge over max-min depend on equal average demand?

Paper: Karma (OSDI 2023), Rachit Agarwal's group, Cornell. Simulator at commit 7312070, run unmodified. Demand is our own derivation from the first 1,000,000 rows of the Snowset main CSV.

## Primary result

Over 9 evaluation windows (the protocol planned 24), the paired contrast C = D(per-user) minus D(common), where D = fairness(Karma) minus fairness(max-min), had mean 0.100, SD 0.054 and 95% t interval [0.058, 0.141]. That meets the sealed target (mean at least 0.05, lower bound above 0). C was positive in 9 of 9 windows. 7 of 9 windows were discordant, so the floor of 3 was met. The cohort is under-powered: 9 of 24 planned windows, against the 21 the power analysis asked for.

## Control beside it

Max-min is the control. Under per-user scaling (every warehouse has the same average demand), Karma beat max-min in 9 of 9 windows: mean fairness 0.108 for Karma against 0.037 for max-min, mean D 0.071. Under common scaling (warehouses keep their relative sizes), Karma beat max-min in 2 of 9 windows: mean fairness 0.656 for Karma against 0.684 for max-min, mean D -0.029. Strict partitioning, the secondary reference, had mean fairness 0.015 (common) and 0.002 (per-user). The full ordering strict < max-min < Karma held in 9 of 9 windows per-user and 2 of 9 common.

Mechanism check: under per-user scaling, Karma's spread of per-user total allocation was below max-min's in 9 of 9 windows. Karma and max-min had equal usage in every window, with means 0.822 (common) and 0.636 (per-user). Strict usage was 0.060 common and 0.070 per-user.

## Difference from the paper

The paper reports Karma ahead of max-min (about 0.67 against about 0.25 in Figure 6(e)). With relative warehouse sizes kept, Karma does not beat max-min in 7 of 9 windows in our setup. This is a difference in setup, not a claim that the paper is wrong: our users are warehouses, our demand is per-second summed memoryUsed from a 1.4% query sample, and the paper's demand script is not released. With equal average demand, which matches the setting of the paper's long-term fairness argument, Karma's lead returns in 9 of 9 windows.

## What failed

- Baseline fidelity: outside tolerance. The ordering strict < max-min < Karma held in 1 of 2 baseline windows. Karma fairness was about 0.30 against the paper's 0.67, and strict usage about 5% against about 60%. The extension was redesigned before the seal because of this.
- A range bug dropped the third development window from the baseline script. It ran only in the power check.
- Extension run 1 exited 1 after 2.6 s because the runner did not create its output directory (AMENDMENT-1.md). Run 2 used the same sealed command and exited 0.
- The cohort rule yields 22 candidate windows, so 24 eligible windows could never be reached. 9 were eligible.

## Limits

- n = 9, under-powered. Warehouses can recur across windows, which is noted, not modelled.
- Allocation metrics only. Nothing here speaks to the paper's EC2 throughput or latency results.
- Our demand derivation is the largest fidelity risk. Absolute fairness levels are not compared with the paper.
- The validator recomputed every count and statistic (29 of 29 checks, 8 of 8 planted corruptions rejected), but not fairness from per-user allocations, because those are not stored.
- A clean rerun matched 312 of 312 fields at 1e-12.

## Unrun

- The full Snowset trace (about 70 million queries) instead of the first 1,000,000 rows: not attempted at quick depth.
- A cohort rule wide enough to reach 24 eligible windows: would need a new protocol and seal.
- Fairness recomputed from per-user allocations: needs the runner to store them.
