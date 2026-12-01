"""Separately implemented validator for the sealed extension run.

Reads only raw outputs (windows.json, progress.jsonl, primary.json, freeze.json) and the rules in
PROTOCOL.md. It never imports the producer code in src/ or scripts/.

Usage: python3 validate/validate_extension.py [run_dir]   (default results/extension-run-2)
Writes results/extension-validation.json, or results/<run_dir name>-validation.json for another run.
"""
import copy
import datetime as dt
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMES = ("strict", "maxmin", "karma")
SCALINGS = ("common", "per_user")
EXACT = 1e-12
PLANNED_N = 24
DEV_DAYS = {"2018-02-21", "2018-02-22", "2018-02-23"}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def candidate_starts():
    """PROTOCOL.md cohort rule: 15:00 and 21:00 UTC, 2018-02-24 through 2018-03-06, time order."""
    out = []
    day = dt.date(2018, 2, 24)
    while day <= dt.date(2018, 3, 6):
        for hour in (15, 21):
            t = dt.datetime(day.year, day.month, day.day, hour, tzinfo=dt.timezone.utc)
            out.append(t.timestamp())
        day += dt.timedelta(days=1)
    return out


def t_pdf(x, df):
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    return c * (1 + x * x / df) ** (-(df + 1) / 2)


def t_cdf(x, df, steps=20000):
    h = x / steps
    s = t_pdf(0, df) + t_pdf(x, df)
    for i in range(1, steps):
        s += (4 if i % 2 else 2) * t_pdf(i * h, df)
    return 0.5 + s * h / 3


def t_quantile(p, df):
    lo, hi = 0.0, 50.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def close(a, b, tol=EXACT):
    return abs(a - b) <= tol


def recompute(windows):
    n = len(windows)
    c = [w["contrast"] for w in windows]
    mean = sum(c) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in c) / (n - 1))
    tq = t_quantile(0.975, n - 1)
    half = tq * sd / math.sqrt(n)
    beats = {s: sum(w[s]["metrics"]["karma"]["fairness"] > w[s]["metrics"]["maxmin"]["fairness"] for w in windows)
             for s in SCALINGS}
    order = {s: sum(w[s]["metrics"]["strict"]["fairness"] < w[s]["metrics"]["maxmin"]["fairness"]
                    < w[s]["metrics"]["karma"]["fairness"] for w in windows) for s in SCALINGS}
    discordant = sum((w["common"]["metrics"]["karma"]["fairness"] > w["common"]["metrics"]["maxmin"]["fairness"])
                     != (w["per_user"]["metrics"]["karma"]["fairness"] > w["per_user"]["metrics"]["maxmin"]["fairness"])
                     for w in windows)
    usage = {s: {k: sum(w[s]["metrics"][k]["usage"] for w in windows) / n for k in SCHEMES} for s in SCALINGS}
    return {
        "n_windows": n,
        "mean_contrast": mean,
        "sd_contrast": sd,
        "t_quantile_0975": tq,
        "ci95": [mean - half, mean + half],
        "target_met": mean >= 0.05 and mean - half > 0,
        "sign_test_positive": sum(x > 0 for x in c),
        "discordant_windows": discordant,
        "karma_beats_maxmin": beats,
        "ordering_strict_lt_maxmin_lt_karma": order,
        "mechanism_per_user_karma_spread_below_maxmin":
            sum(w["per_user"]["spread_karma"] < w["per_user"]["spread_maxmin"] for w in windows),
        "mean_usage": usage,
    }


def check_run(windows_doc, progress, primary):
    """Return a list of (name, ok, detail). Any False means the run is rejected."""
    checks = []
    windows = windows_doc["windows"]
    cands = candidate_starts()

    checks.append(("candidate count is 22 by the cohort rule", len(cands) == 22, f"{len(cands)} candidates"))
    checks.append(("cohort_size equals number of windows", windows_doc["cohort_size"] == len(windows),
                   f"{windows_doc['cohort_size']} vs {len(windows)}"))

    prog_starts = [p["start_s"] for p in progress]
    checks.append(("progress scanned candidates in rule order", prog_starts == cands[:len(prog_starts)],
                   f"{len(prog_starts)} progress rows"))
    eligible = [p["start_s"] for p in progress if p["eligible"]]
    checks.append(("cohort membership equals eligible windows in progress", [w["start_s"] for w in windows] == eligible,
                   f"{len(eligible)} eligible, {len(windows)} in cohort"))
    checks.append(("scan stopped at 24 eligible or exhausted candidates",
                   len(eligible) == PLANNED_N or len(prog_starts) == len(cands), f"{len(prog_starts)} of {len(cands)} scanned"))

    seeds_ok = all(w["seed"] == cands.index(w["start_s"]) for w in windows if w["start_s"] in cands)
    checks.append(("seed equals candidate position", seeds_ok and all(w["start_s"] in cands for w in windows), ""))
    times = [w["start_s"] for w in windows]
    checks.append(("windows in strictly increasing time order", times == sorted(set(times)), ""))
    dev = [t for t in times if dt.datetime.fromtimestamp(t, dt.timezone.utc).date().isoformat() in DEV_DAYS]
    checks.append(("no development-slice window in cohort", not dev, f"{len(dev)} dev windows"))

    bad_range, bad_d, bad_c, bad_users, bad_usage_eq = [], [], [], [], []
    for w in windows:
        for s in SCALINGS:
            m = w[s]["metrics"]
            for k in SCHEMES:
                if not (0 <= m[k]["fairness"] <= 1 and 0 <= m[k]["usage"] <= 1):
                    bad_range.append((w["start_s"], s, k))
                if m[k]["users_with_demand"] != 100:
                    bad_users.append((w["start_s"], s, k))
            if not close(w[s]["d_karma_minus_maxmin"], m["karma"]["fairness"] - m["maxmin"]["fairness"]):
                bad_d.append((w["start_s"], s))
            # Both per-quantum max-min and Karma are Pareto efficient (paper Sections 3 and 5), so usage must agree.
            if not close(m["karma"]["usage"], m["maxmin"]["usage"], 1e-9):
                bad_usage_eq.append((w["start_s"], s))
        if not close(w["contrast"], w["per_user"]["d_karma_minus_maxmin"] - w["common"]["d_karma_minus_maxmin"]):
            bad_c.append(w["start_s"])
    checks.append(("fairness and usage within [0, 1]", not bad_range, str(bad_range[:3])))
    checks.append(("100 users with demand per scheme and scaling", not bad_users, str(bad_users[:3])))
    checks.append(("D = fairness(karma) - fairness(maxmin) per window and scaling", not bad_d, str(bad_d[:3])))
    checks.append(("C = D(per_user) - D(common) per window", not bad_c, str(bad_c[:3])))
    checks.append(("usage(karma) equals usage(maxmin)", not bad_usage_eq, str(bad_usage_eq[:3])))

    if len(windows) < 2:
        checks.append(("at least 2 windows for an interval", False, ""))
        return checks, {}
    r = recompute(windows)
    p = primary["primary"]
    checks.append(("primary n_windows", primary["n_windows"] == r["n_windows"], f"{r['n_windows']}"))
    checks.append(("under_powered flag", primary["under_powered"] == (r["n_windows"] < PLANNED_N), ""))
    checks.append(("mean_contrast", close(p["mean_contrast"], r["mean_contrast"]), f"{r['mean_contrast']:.6f}"))
    checks.append(("sd_contrast", close(p["sd_contrast"], r["sd_contrast"]), f"{r['sd_contrast']:.6f}"))
    checks.append(("t quantile (own integration, 1e-6)", close(p["t_quantile_0975"], r["t_quantile_0975"], 1e-6),
                   f"{r['t_quantile_0975']:.6f}"))
    checks.append(("ci95 (1e-6, follows t quantile)",
                   all(close(a, b, 1e-6) for a, b in zip(p["ci95"], r["ci95"])), str([round(x, 6) for x in r["ci95"]])))
    checks.append(("verdict matches target rule", (p["verdict"] == "target met") == r["target_met"], p["verdict"]))
    for key in ("sign_test_positive", "discordant_windows", "mechanism_per_user_karma_spread_below_maxmin"):
        checks.append((key, primary[key] == r[key], f"{r[key]}"))
    checks.append(("discordant floor flag", primary["discordant_floor_met"] == (r["discordant_windows"] >= 3), ""))
    for key in ("karma_beats_maxmin", "ordering_strict_lt_maxmin_lt_karma"):
        checks.append((key, primary[key] == r[key], json.dumps(r[key])))
    usage_ok = all(close(primary["mean_usage"][s][k], r["mean_usage"][s][k]) for s in SCALINGS for k in SCHEMES)
    checks.append(("mean_usage", usage_ok, ""))
    return checks, r


def corruptions(windows_doc):
    w = windows_doc["windows"]

    def reorder(d):
        d["windows"][0], d["windows"][1] = d["windows"][1], d["windows"][0]

    def score_change(d):
        d["windows"][3]["per_user"]["metrics"]["karma"]["fairness"] += 0.01

    def contrast_change(d):
        d["windows"][2]["contrast"] += 0.001

    def drop_window(d):
        d["windows"].pop(4)
        d["cohort_size"] -= 1

    def add_dev_window(d):
        extra = copy.deepcopy(d["windows"][0])
        extra["start_s"] = dt.datetime(2018, 2, 23, 21, tzinfo=dt.timezone.utc).timestamp()
        d["windows"].insert(0, extra)
        d["cohort_size"] += 1

    def label_flip(d):
        m = d["windows"][5]["common"]["metrics"]
        m["karma"], m["maxmin"] = m["maxmin"], m["karma"]

    def scaling_flip(d):
        x = d["windows"][6]
        x["common"], x["per_user"] = x["per_user"], x["common"]

    def seed_change(d):
        d["windows"][7]["seed"] += 1

    tests = [("reorder two windows", reorder), ("score change: one Karma fairness +0.01", score_change),
             ("score change: one contrast +0.001", contrast_change), ("membership change: drop a window", drop_window),
             ("membership change: add a dev-slice window", add_dev_window),
             ("label flip: karma and maxmin swapped in one window", label_flip),
             ("label flip: common and per_user swapped in one window", scaling_flip),
             ("seed change in one window", seed_change)]
    assert len(w) >= 8
    return tests


def main(run_dir):
    paths = {k: f"{run_dir}/{k}" for k in ("windows.json", "progress.jsonl", "primary.json")}
    windows_doc = load(paths["windows.json"])
    with open(os.path.join(PKG, paths["progress.jsonl"])) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    primary = load(paths["primary.json"])

    raw, rec = check_run(windows_doc, progress, primary)

    freeze = load("results/freeze.json")
    seal_bad = [f for f, h in freeze["files"].items() if sha256(os.path.join(PKG, f)) != h]
    raw.append(("sealed file hashes match results/freeze.json", not seal_bad, f"{len(freeze['files']) - len(seal_bad)} of {len(freeze['files'])} match"))
    raw.append(("primary.json run_dir matches", primary["run_dir"] == run_dir, primary["run_dir"]))

    tests = []
    for name, fn in corruptions(windows_doc):
        d = copy.deepcopy(windows_doc)
        fn(d)
        c, _ = check_run(d, progress, primary)
        tests.append({"name": name, "rejected": not all(ok for _, ok, _ in c),
                      "failed_checks": [n for n, ok, _ in c if not ok]})

    checks = [{"name": n, "ok": bool(ok), "detail": det} for n, ok, det in raw]
    inputs = {p: sha256(os.path.join(PKG, p)) for p in list(paths.values()) + ["results/freeze.json", "PROTOCOL.md"]}
    out = {
        "label": "separately implemented local validation",
        "validator": "validate/validate_extension.py",
        "inputs": inputs,
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {"primary_endpoint": rec.get("mean_contrast"), **rec},
        "not_checked": ["per-user fairness and usage from allocations: windows.json stores per-scheme metrics, not "
                        "per-user allocation series, so welfare min/max is not recomputed from raw allocations"],
    }
    name = "extension" if run_dir == "results/extension-run-2" else os.path.basename(run_dir)
    with open(os.path.join(PKG, "results", f"{name}-validation.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(("PASS" if out["passed"] else "FAIL") + f": {sum(c['ok'] for c in checks)} of {len(checks)} checks, "
          f"{sum(t['rejected'] for t in tests)} of {len(tests)} corruptions rejected")
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "results/extension-run-2"))
