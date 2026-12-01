# scripts

- `run_baseline.py`: development-slice baseline against Figure 6(e) (results/baseline/).
- `run_extension.py`: the sealed extension runner. Takes a new, already created run directory, checks the seal in results/freeze.json and refuses to overwrite.
- `analyze_extension.py`: primary endpoint (mean contrast, t interval, sign test) into `<run dir>/primary.json`. Not sealed.
- `rerun_clean.py`: clean rerun with the query pickle cache bypassed.
- `summarize_findings.py`: mean fairness per scheme and scaling into results/findings-summary.json.
