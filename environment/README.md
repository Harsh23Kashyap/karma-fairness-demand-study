# Environment

Fresh machine setup:

1. Install uv (0.11.31 used here) and Python 3.13.
2. `cd environment && uv sync` installs numpy 2.3.5 and pytest 8.4.2 from `uv.lock`.
3. Clone the Karma simulator at commit 731207035191079cea414575a82756b6fccdc9e6 from https://github.com/resource-disaggregation/karma into `cache/study-033/karma`.
4. Stream the Snowset slice: `curl -sL https://www.cs.cornell.edu/~midhul/snowset/snowset-main.csv.gz | gunzip | head -n 1000001 > cache/study-033/snowset-head-1m.csv` and check the sha256 in FEASIBILITY.md.
5. Tests: `environment/.venv/bin/python -m pytest -q tests`.

Paths in `src/karma_repro.py` are absolute to this laptop's checkout; change `ROOT` on another machine.
