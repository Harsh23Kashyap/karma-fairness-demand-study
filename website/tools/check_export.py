"""Accept an exported window comparison only if it matches dist/data.json exactly. Exit 1 otherwise."""
import hashlib
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def main(path):
    exp = json.load(open(path))
    data = json.load(open(os.path.join(SITE, "dist", "data.json")))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not hash to its own data_sha256")
    if exp.get("schema") != 1 or exp.get("package_version") != data["package_version"]:
        problems.append("schema or package version differs")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export was made from different data")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim ids missing or unknown")
    if exp.get("windows_source_sha256") != data["windows_source_sha256"]:
        problems.append("windows source hash differs")
    by_start = {w["start_s"]: w for w in data["windows"]}
    rows = exp.get("windows", [])
    if not rows:
        problems.append("no windows in export")
    for row in rows:
        src = by_start.get(row.get("start_s"))
        if src is None:
            problems.append(f"window {row.get('start_s')} not in data")
            continue
        for scaling in ("common", "per_user"):
            if row.get(scaling) != src[scaling]:
                problems.append(f"window {row['start_s']} {scaling} values differ")
        if row.get("contrast") != src["contrast"]:
            problems.append(f"window {row['start_s']} contrast differs")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(rows)} windows)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
