# Karma on Snowset demand: does the fairness lead need equal average demand?

An independent study of Karma: Resource Allocation for Dynamic Demands (OSDI 2023). We ran the authors' released simulator, unmodified, on demand derived from a slice of the Snowset trace and asked one question.

## Question

On Snowset-derived demand, is the fairness gap between Karma and per-quantum max-min larger when every user has the same average demand than when users keep their relative sizes?

## Finding

Over 9 evaluation windows (the sealed protocol planned 24), the paired contrast C = D(per-user) minus D(common), where D = fairness(Karma) minus fairness(max-min), had mean 0.100 and 95% t interval [0.058, 0.141]. That meets the sealed target (mean at least 0.05, lower bound above 0), but the cohort is under-powered: 9 windows against the 21 the power check asked for.

Control: max-min. With equal average demand per warehouse, Karma beat max-min in 9 of 9 windows (mean fairness 0.108 against 0.037). With relative warehouse sizes kept, Karma beat max-min in 2 of 9 windows (0.656 against 0.684). Karma and max-min had the same mean usage: 0.822 with relative sizes kept and 0.636 with equal average demand. The paper's Figure 6(e) shows Karma ahead of max-min; our relative-sizes result differs. We read that as a difference in setup: our users are warehouses and our demand derivation is our own.

## What was reproduced, extended and built

- Reproduced (outside tolerance): the strict < max-min < Karma fairness ordering of Figure 6(e) held in 1 of 2 baseline windows. See BASELINE_FIDELITY.md.
- Extended and measured: the common against per-user scaling contrast above, sealed in PROTOCOL.md and results/freeze.json before the cohort ran. AMENDMENT-1.md records the one correction (the runner did not create its output directory on run 1).
- Application: website/ shows the 9 windows, a scaling switch, an evidence ledger, a window comparison and an export of the shown data.

## Install and run

```
cd environment && uv sync && cd ..
environment/.venv/bin/python -m pytest -q tests
python3 -B validate/validate_extension.py results/extension-run-2
python3 -B validate/compare_rerun.py results/extension-run-2 results/rerun-1
```

The simulator (https://github.com/resource-disaggregation/karma, commit 7312070) and the Snowset slice are not in this repository; environment/README.md gives the commands to fetch them. `ROOT` in src/karma_repro.py is an absolute path and must be changed on another machine. The extension itself is `scripts/run_extension.py <new run dir>`; the clean rerun is `scripts/rerun_clean.py`.

Site:

```
cd website && npm ci && npm run build && npm run check
npm run preview
```

## Evidence labels

- actual local execution: the extension run, the baseline, the findings.
- separately implemented local validation: validate/validate_extension.py passed 29 of 29 checks on the run and rejected 8 of 8 planted corruptions.
- clean rerun: 312 of 312 fields matched at 1e-12.
- locally QA checked: the site, 40 of 40 checks on the last QA run.
- awaiting deployment: the hosted site.

## Limits

- n = 9, under-powered; warehouses can recur across windows, which is noted, not modelled.
- Demand comes from the first 1,000,000 Snowset rows, about 1.4% of the trace, with users as warehouses. This derivation is the largest fidelity risk.
- Allocation metrics only. Nothing here speaks to the paper's EC2 throughput or latency results.
- The validator does not recompute fairness from per-user allocations, because those are not stored.

## Licenses and credits

Our code is MIT (LICENSE). The Karma simulator and the Snowset trace are Apache License 2.0 and are not copied here. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Built by Harsh Kashyap. An independent study, not affiliated with or endorsed by the paper's authors.
