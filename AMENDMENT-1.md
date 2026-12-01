# Amendment 1: create the run directory before the sealed runner starts

Written 2026-12-01, after run 1 failed and before run 2 started. No sealed file is changed.

## What happened

Run 1 used the exact command in PROTOCOL.md (Unrun), with output directory `results/extension-run-1`. It exited 1 after 2.6 seconds. The runner calls `append_progress` on `results/extension-run-1/progress.jsonl` after the first window, but `append_progress` opens the file in append mode and does not create the directory, so Python raised `FileNotFoundError`. No window result was written. The full stdout, stderr and input hashes are kept in `results/receipts/extension-run-1.json.gz`.

## Correction

Run 2 uses a new directory, `results/extension-run-2`, created empty (`mkdir`) before the same sealed command is started with `results/extension-run-2` as its argument. The runner, simulator, cohort rule, seeds and analysis plan are unchanged. The seal in `results/freeze.json` was checked before run 2 and all 7 hashes matched.

## Effect on the protocol

None on the question, cohort or endpoint. The run directory name in the primary analysis changes from `results/extension-run-1` to `results/extension-run-2`.
