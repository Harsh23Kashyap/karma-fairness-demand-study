# Claims

Every sentence and number for the site or email, with its evidence. Paths are relative to the package.

## C1

Over 9 evaluation windows (24 planned), the paired contrast C had mean 0.100 with 95% t interval [0.058, 0.141], meeting the sealed target.

- Label: actual local execution
- Evidence: results/extension-run-2/primary.json#/primary/mean_contrast, results/extension-run-2/primary.json#/primary/ci95, results/extension-run-2/primary.json#/n_windows, results/extension-run-2/primary.json#/planned_n, results/extension-validation.json#/passed
- Display values: 9, 24, 0.100, 95, 0.058, 0.141

## C2

C was positive in 9 of 9 windows, and 7 of 9 windows were discordant.

- Label: actual local execution
- Evidence: results/extension-run-2/primary.json#/sign_test_positive, results/extension-run-2/primary.json#/discordant_windows
- Display values: 9, 7

## C3

With equal average demand per warehouse, Karma beat max-min in 9 of 9 windows: mean fairness 0.108 against 0.037.

- Label: actual local execution
- Evidence: results/extension-run-2/primary.json#/karma_beats_maxmin/per_user, results/findings-summary.json#/per_user/mean_fairness
- Display values: 9, 0.108, 0.037

## C4

With relative warehouse sizes kept, Karma beat max-min in 2 of 9 windows: mean fairness 0.656 against 0.684.

- Label: actual local execution
- Evidence: results/extension-run-2/primary.json#/karma_beats_maxmin/common, results/findings-summary.json#/common/mean_fairness
- Display values: 2, 9, 0.656, 0.684

## C5

Karma and max-min had the same mean usage: 0.822 with relative sizes kept and 0.636 with equal average demand.

- Label: actual local execution
- Evidence: results/extension-run-2/primary.json#/mean_usage
- Display values: 0.822, 0.636

## C6

The cohort is under-powered: 9 of 24 planned windows, against 21 from the power analysis.

- Label: actual local execution
- Evidence: results/extension-run.json#/cohort, PROTOCOL.md
- Display values: 9, 24, 21

## C7

The baseline was outside tolerance: the strict < max-min < Karma ordering held in 1 of 2 baseline windows.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/baseline/dev-baseline.json
- Display values: 1, 2

## C8

A clean rerun matched 312 of 312 fields at 1e-12.

- Label: clean rerun
- Evidence: results/rerun.json#/leaves_compared, results/rerun.json#/matched
- Display values: 312, 1e-12

## C9

A separate validator passed 29 of 29 checks and rejected 8 of 8 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, CONTINUATION.md
- Display values: 29, 8

## C10

Demand comes from the first 1,000,000 Snowset rows, about 1.4% of the trace, with users as warehouses.

- Label: actual local execution
- Evidence: FEASIBILITY.md, BASELINE_FIDELITY.md
- Display values: 1,000,000, 1.4
