"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


WINDOWS = "results/extension-run-2/windows.json"
SCHEMES = ("strict", "maxmin", "karma")


def project_window(w):
    out = {"start_s": w["start_s"], "seed": w["seed"], "contrast": w["contrast"]}
    for scaling in ("common", "per_user"):
        block = w[scaling]
        out[scaling] = {
            "fairness": {s: block["metrics"][s]["fairness"] for s in SCHEMES},
            "usage": {s: block["metrics"][s]["usage"] for s in SCHEMES},
            "d_karma_minus_maxmin": block["d_karma_minus_maxmin"],
        }
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    windows = json.load(open(os.path.join(PKG, WINDOWS)))["windows"]
    data["windows_source"] = WINDOWS
    data["windows_source_sha256"] = sha256(os.path.join(PKG, WINDOWS))
    data["windows"] = [project_window(w) for w in windows]
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
