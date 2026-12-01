"""Sealed extension: Karma minus max-min fairness under common versus per-user demand scaling, 24 windows."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
from prt.integrity import append_progress, check_seal, open_new  # noqa: E402
import karma_repro as kr  # noqa: E402

COHORT_SIZE = 24
CANDIDATE_STARTS = kr.window_starts("2018-02-24", "2018-03-07", hours=[15, 21])


def total_alloc_spread(allocs):
    totals = [sum(a) for a in allocs.values()]
    return max(totals) / max(min(totals), 1)


def evaluate_window(queries, start, seed):
    row = {"start_s": start, "seed": seed}
    for norm in ("common", "per_user"):
        d = kr.window_demands(queries, start, seed=seed, normalize=norm)
        if d is None:
            return None
        allocs = kr.run_schemes(d)
        m = {k: kr.metrics(d, a) for k, a in allocs.items()}
        row[norm] = {"metrics": m, "d_karma_minus_maxmin": m["karma"]["fairness"] - m["maxmin"]["fairness"],
                     "spread_karma": total_alloc_spread(allocs["karma"]),
                     "spread_maxmin": total_alloc_spread(allocs["maxmin"])}
    row["contrast"] = row["per_user"]["d_karma_minus_maxmin"] - row["common"]["d_karma_minus_maxmin"]
    return row


def main(run_dir):
    problems = check_seal(PKG)
    if problems:
        sys.exit("seal check failed: " + "; ".join(problems))
    out_path = os.path.join(PKG, run_dir, "windows.json")
    if os.path.exists(out_path):
        sys.exit("refusing to overwrite " + out_path)
    queries = kr.load_queries()
    rows = []
    for i, start in enumerate(CANDIDATE_STARTS):
        if len(rows) == COHORT_SIZE:
            break
        row = evaluate_window(queries, start, seed=i)
        append_progress(os.path.join(PKG, run_dir, "progress.jsonl"),
                        {"start_s": start, "eligible": row is not None})
        if row is not None:
            rows.append(row)
    with open_new(out_path) as f:
        json.dump({"cohort_size": len(rows), "windows": rows}, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/extension-run-1")
