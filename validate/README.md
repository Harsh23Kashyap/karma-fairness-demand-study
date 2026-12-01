# validate

- `validate_extension.py <run dir>`: stdlib-only validator that imports no producer module. It checks the cohort rule, window membership, seeds, per-window identities and every count and statistic in primary.json, plus the 7 seal hashes, and writes `results/<run name>-validation.json`. On results/extension-run-2 it passes 29 of 29 checks.
- `compare_rerun.py <original> <rerun>`: compares every field of windows.json, progress.jsonl and primary.json at an absolute tolerance of 1e-12.
