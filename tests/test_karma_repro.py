import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import karma_repro as kr  # noqa: E402


def toy_queries():
    q = []
    for i in range(kr.N_USERS):
        q.append((f"w{i}", 100.0 + i, 100.0 + i + 50, (i + 1) * 1000))
    return q


def test_common_scaling_mean_is_fair_share():
    d = kr.window_demands(toy_queries(), 0.0, n_quanta=900, seed=1)
    mean = sum(map(sum, d.values())) / (kr.N_USERS * 900)
    assert kr.FAIR_SHARE <= mean < kr.FAIR_SHARE + 1


def test_per_user_scaling_equalizes_means():
    d = kr.window_demands(toy_queries(), 0.0, n_quanta=900, seed=1, normalize="per_user")
    means = [sum(s) / 900 for s in d.values()]
    assert max(means) - min(means) < 1.0


def test_too_few_users_returns_none():
    assert kr.window_demands(toy_queries()[:10], 0.0) is None


def test_metrics_perfect_allocation():
    d = {"a": [1, 2], "b": [3, 0]}
    m = kr.metrics(d, d)
    assert m["fairness"] == 1.0


def test_schemes_respect_capacity_and_strict_is_flat():
    d = kr.window_demands(toy_queries(), 0.0, n_quanta=900, seed=1)
    allocs = kr.run_schemes(d)
    for name in ("maxmin", "karma"):
        for t in range(900):
            assert sum(allocs[name][u][t] for u in d) <= kr.CAPACITY
    assert all(v == kr.FAIR_SHARE for s in allocs["strict"].values() for v in s)


def test_extension_refuses_broken_seal(monkeypatch, tmp_path):
    import pytest
    import run_extension as rx
    monkeypatch.setattr(rx, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit):
        rx.main(str(tmp_path / "run"))


def test_extension_refuses_overwrite(monkeypatch, tmp_path):
    import pytest
    import run_extension as rx
    monkeypatch.setattr(rx, "check_seal", lambda pkg: [])
    (tmp_path / "run").mkdir()
    (tmp_path / "run" / "windows.json").write_text("{}")
    with pytest.raises(SystemExit):
        rx.main(str(tmp_path / "run"))
