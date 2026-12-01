"""Primary endpoint and secondary measures from a sealed extension run, as PROTOCOL.md defines them."""
import json
import math
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The toolkit sits two levels above the package (<workspace>/toolkit); PRT_TOOLKIT overrides it.
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")))
from prt.integrity import open_new  # noqa: E402

PLANNED_N = 24
TARGET = 0.05
TIE_MARGIN = 0.03


def t_cdf(x, df, steps=20000):
    """Student t CDF by Simpson integration of the density from 0 to |x|."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    pdf = lambda u: c * (1 + u * u / df) ** (-(df + 1) / 2)  # noqa: E731
    a, b = 0.0, abs(x)
    h = (b - a) / steps
    s = pdf(a) + pdf(b) + sum((4 if i % 2 else 2) * pdf(a + i * h) for i in range(1, steps))
    half = s * h / 3
    return 0.5 + half if x >= 0 else 0.5 - half


def t_quantile(p, df):
    lo, hi = 0.0, 50.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def main(run_dir):
    data = json.load(open(os.path.join(PKG, run_dir, "windows.json")))
    rows = data["windows"]
    n = len(rows)
    c = [r["contrast"] for r in rows]
    mean = statistics.fmean(c)
    sd = statistics.stdev(c)
    tq = t_quantile(0.975, n - 1)
    lo, hi = mean - tq * sd / math.sqrt(n), mean + tq * sd / math.sqrt(n)
    if mean >= TARGET and lo > 0:
        verdict = "target met"
    elif lo >= -TIE_MARGIN and hi <= TIE_MARGIN:
        verdict = "tie"
    elif hi < 0:
        verdict = "reversed"
    else:
        verdict = "inconclusive"
    wins = {s: [r[s]["d_karma_minus_maxmin"] > 0 for r in rows] for s in ("common", "per_user")}
    discordant = sum(a != b for a, b in zip(wins["common"], wins["per_user"]))
    order = {s: sum(r[s]["metrics"]["strict"]["fairness"] < r[s]["metrics"]["maxmin"]["fairness"]
                    < r[s]["metrics"]["karma"]["fairness"] for r in rows) for s in ("common", "per_user")}
    mech = sum(r["per_user"]["spread_karma"] < r["per_user"]["spread_maxmin"] for r in rows)
    usage = {s: {k: statistics.fmean(r[s]["metrics"][k]["usage"] for r in rows)
                 for k in ("strict", "maxmin", "karma")} for s in ("common", "per_user")}
    out = {
        "run_dir": run_dir, "n_windows": n, "planned_n": PLANNED_N, "under_powered": n < PLANNED_N,
        "primary": {"mean_contrast": mean, "sd_contrast": sd, "t_quantile_0975": tq,
                    "ci95": [lo, hi], "target": "mean >= 0.05 and ci95 lower bound > 0", "verdict": verdict},
        "sign_test_positive": sum(x > 0 for x in c),
        "discordant_windows": discordant,
        "discordant_floor_met": discordant >= 3,
        "karma_beats_maxmin": {s: sum(v) for s, v in wins.items()},
        "ordering_strict_lt_maxmin_lt_karma": order,
        "mechanism_per_user_karma_spread_below_maxmin": mech,
        "mean_usage": usage,
    }
    with open_new(os.path.join(PKG, run_dir, "primary.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/extension-run-2")
