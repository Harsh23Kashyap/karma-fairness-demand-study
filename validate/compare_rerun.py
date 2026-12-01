"""Compare a clean rerun against the original run by PROTOCOL.md's rerun rule (any difference above 1e-12 is a
non-match). Writes results/rerun.json. Does not import producer code.

Usage: python3 validate/compare_rerun.py <original_dir> <rerun_dir>
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOL = 1e-12
# Workspace root used only to print the commands this rerun used; PRT_WORKSPACE overrides it.
WS = os.environ.get("PRT_WORKSPACE", os.path.dirname(os.path.dirname(PKG)))


def leaves(x, path=""):
    if isinstance(x, dict):
        for k in sorted(x):
            yield from leaves(x[k], f"{path}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}/{i}")
    else:
        yield path, x


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f) if rel.endswith(".json") else [json.loads(line) for line in f if line.strip()]


def main(orig, rerun):
    excluded = ["primary.json#/run_dir"]
    compared, differences, n_leaves = [], [], 0
    for name in ("windows.json", "progress.jsonl", "primary.json"):
        a, b = dict(leaves(load(f"{orig}/{name}"))), dict(leaves(load(f"{rerun}/{name}")))
        compared.append(f"{name}#/**")
        for key in sorted(set(a) | set(b)):
            if f"{name}#{key}" in excluded:
                continue
            n_leaves += 1
            va, vb = a.get(key), b.get(key)
            num = isinstance(va, (int, float)) and isinstance(vb, (int, float)) and not isinstance(va, bool)
            if (num and abs(va - vb) > TOL) or (not num and va != vb):
                differences.append({"field": f"{name}#{key}", "original": va, "rerun": vb})
    out = {
        "label": "clean rerun",
        "environment": "the locked environment/.venv (uv.lock, numpy 2.3.5), not rebuilt; python -B with "
                       "PYTHONDONTWRITEBYTECODE=1; the parsed-query pickle cache bypassed and rebuilt from the CSV "
                       "into a fresh path (sha256 identical to the cached pickle)",
        "commands": [
            f"mkdir -p results/rerun-1 {WS}/cache/study-033/rerun-tmp",
            f"cd {WS}/toolkit && python3 -m prt heavy -- /usr/bin/env "
            f"PYTHONDONTWRITEBYTECODE=1 {WS}/projects/study-033/"
            f"environment/.venv/bin/python -B {WS}/projects/study-033/"
            f"scripts/rerun_clean.py results/rerun-1 {WS}/cache/"
            "study-033/rerun-tmp/queries-1m-fresh.pkl",
            f"cd {WS}/toolkit && python3 -m prt heavy -- /usr/bin/env "
            f"PYTHONDONTWRITEBYTECODE=1 {WS}/projects/study-033/"
            f"environment/.venv/bin/python -B {WS}/projects/study-033/"
            "scripts/analyze_extension.py results/rerun-1",
            f"python3 -B validate/compare_rerun.py {orig} {rerun}",
        ],
        "original": orig,
        "rerun": rerun,
        "compared": compared,
        "leaves_compared": n_leaves,
        "excluded_fields": excluded + ["timings (not recorded in these files)"],
        "tolerances": {"numeric": f"absolute {TOL} (PROTOCOL.md Rerun tolerance)", "non-numeric": "exact"},
        "methods_rerun": ["strict", "maxmin (control)", "karma"],
        "matched": not differences,
        "differences": differences,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(("MATCH" if out["matched"] else "NON-MATCH") + f": {n_leaves - len(differences)} of {n_leaves} fields")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
