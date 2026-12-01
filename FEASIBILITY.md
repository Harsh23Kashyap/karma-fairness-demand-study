# Feasibility

- Machine: Apple laptop, CPU only. Python 3.13.14 in a uv 0.11.31 environment (`environment/`), pins numpy 2.3.5 (imported by the authors' `allocator_inc.py`) and pytest 8.4.2; lockfile `environment/uv.lock`.
- Install commands used: `cd environment && UV_CACHE_DIR=<repo>/cache/uv uv lock && uv sync`.
- Inputs, pinned:
  - Karma simulator, commit 731207035191079cea414575a82756b6fccdc9e6, Apache 2.0, in `cache/study-033/karma` (imported, not copied).
  - Snowset main CSV, first 1,000,001 lines (header plus 1,000,000 rows) streamed with `curl -sL https://www.cs.cornell.edu/~midhul/snowset/snowset-main.csv.gz | gunzip | head -n 1000001`, saved as `cache/study-033/snowset-head-1m.csv`, 398,990,921 bytes, sha256 40bf6510fb625b92a7beec9839b657ddfb012c244c9384c74cc35dd15295aa6d. The stream took 36 s. Parsed cache `cache/study-033/queries-1m.pkl`, sha256 734d570259262d9a3b920e9f0d8ef2121a35d89880a2ae7141c95c914a912e27.
- Preflight: 7 of 7 unit tests pass (`environment/.venv/bin/python -m pytest -q tests`). The baseline run took 1 min 50 s wall time including the one-time CSV parse; each window takes under 1 s for all three schemes.
- Slice facts: the 1,000,000 rows span 2018-02-21 20:00 to 2018-03-07 04:11 UTC and 734 warehouses, and are not grouped by warehouse (430,581 runs), so each window sees a sample of each warehouse's queries.
- Extension cost estimate: 24 windows x 2 scalings x 3 schemes, under 2 minutes. Not run.
