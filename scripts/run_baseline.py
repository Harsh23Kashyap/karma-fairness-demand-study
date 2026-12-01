"""Development-slice baseline: strict, max-min and Karma on 3 windows (2018-02-21..23, 21:00 UTC)."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
from prt.integrity import open_new  # noqa: E402
import karma_repro as kr  # noqa: E402

DEV_STARTS = kr.window_starts("2018-02-21", "2018-02-23", hours=[21])


def main():
    out_path = os.path.join(PKG, "results/baseline/dev-baseline.json")
    if os.path.exists(out_path):
        sys.exit("refusing to overwrite " + out_path)
    queries = kr.load_queries()
    rows = []
    for start in DEV_STARTS:
        t0 = time.time()
        d = kr.window_demands(queries, start, seed=0)
        if d is None:
            rows.append({"start_s": start, "skipped": "fewer than 100 active warehouses"})
            continue
        allocs = kr.run_schemes(d)
        rows.append({"start_s": start, "seconds": round(time.time() - t0, 2),
                     **{k: kr.metrics(d, a) for k, a in allocs.items()}})
        print(json.dumps(rows[-1]), flush=True)
    with open_new(out_path) as f:
        json.dump({"windows": rows, "n_users": kr.N_USERS, "n_quanta": kr.N_QUANTA, "alpha": 0.5,
                   "init_credits": kr.INIT_CREDITS, "seed": 0}, f, indent=1)


if __name__ == "__main__":
    main()
