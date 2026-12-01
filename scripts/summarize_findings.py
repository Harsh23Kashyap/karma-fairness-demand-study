"""Per-scheme mean fairness and mean D per scaling over the cohort, for FINDINGS.md."""
import json
import statistics
import sys

run_dir = sys.argv[1] if len(sys.argv) > 1 else "results/extension-run-2"
windows = json.load(open(f"{run_dir}/windows.json"))["windows"]
out = {"run_dir": run_dir, "n_windows": len(windows)}
for scaling in ("common", "per_user"):
    out[scaling] = {
        "mean_fairness": {s: statistics.mean(w[scaling]["metrics"][s]["fairness"] for w in windows) for s in ("strict", "maxmin", "karma")},
        "mean_d_karma_minus_maxmin": statistics.mean(w[scaling]["d_karma_minus_maxmin"] for w in windows),
    }
json.dump(out, open("results/findings-summary.json", "w"), indent=1)
print(json.dumps(out, indent=1))
