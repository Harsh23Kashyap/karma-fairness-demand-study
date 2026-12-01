# Data and licenses

| Item | Source | License | In this repository |
|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/) | written for this study | MIT (LICENSE) | yes |
| Karma simulator, commit 7312070 | https://github.com/resource-disaggregation/karma | Apache License 2.0 | no; imported from a local clone, run unmodified |
| Snowset main CSV, first 1,000,000 rows | https://github.com/resource-disaggregation/snowset (file at https://www.cs.cornell.edu/~midhul/snowset/snowset-main.csv.gz) | Apache License 2.0, open for research and education use | no; streamed slice kept outside the repository, sha256 in FEASIBILITY.md |
| Derived results (results/) | our runs on the slice above | MIT, with the Snowset terms applying to the underlying data | yes, per-scheme metrics only, no raw trace rows |
| Karma paper (OSDI 2023) | authors' PDF | authors' copyright | no; cited only |
| Python packages numpy 2.3.5, pytest 8.4.2 | PyPI | BSD-3-Clause and MIT | no; pinned in environment/uv.lock |
| Vite and TypeScript | npm | MIT and Apache License 2.0 | no; development dependencies in website/package-lock.json |

results/ holds per-scheme metrics and window summaries only; no raw Snowset rows are copied into this repository.
