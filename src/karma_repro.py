"""Snowset slice to per-user demand series, then strict, max-min and Karma allocation metrics.

The allocators are the authors' simulator (Apache 2.0) loaded from the shared cache, not copies.
"""
import csv
import math
import os
import pickle
import random
import sys
from datetime import datetime, timezone

ROOT = "../.."
KARMA_DIR = os.path.join(ROOT, "cache/study-033/karma")
SLICE_CSV = os.path.join(ROOT, "cache/study-033/snowset-head-1m.csv")
QUERY_CACHE = os.path.join(ROOT, "cache/study-033/queries-1m.pkl")

if KARMA_DIR not in sys.path:
    sys.path.insert(0, KARMA_DIR)
from simulator.allocator import Allocator, MaxMinAllocator, StaticAllocator  # noqa: E402

N_USERS = 100
N_QUANTA = 900
FAIR_SHARE = 10
CAPACITY = N_USERS * FAIR_SHARE
INIT_CREDITS = 900_000


def _epoch(ts):
    return datetime.fromisoformat(ts).astimezone(timezone.utc).timestamp()


def load_queries(csv_path=SLICE_CSV, cache_path=QUERY_CACHE):
    """Rows as (warehouseId, start_s, end_s, memoryUsed bytes), cached as a pickle."""
    if os.path.exists(cache_path):
        with open(cache_path, "rb") as f:
            return pickle.load(f)
    out = []
    with open(csv_path, newline="") as f:
        r = csv.reader(f)
        h = next(r)
        iw, ic, ie, im = (h.index(c) for c in ("warehouseId", "createdTime", "endTime", "memoryUsed"))
        for row in r:
            out.append((row[iw], _epoch(row[ic]), _epoch(row[ie]), int(row[im])))
    with open(cache_path, "xb") as f:
        pickle.dump(out, f)
    return out


def window_demands(queries, start_s, n_users=N_USERS, n_quanta=N_QUANTA, seed=0, normalize="common"):
    """Per-second memory demand of n_users warehouses drawn at random from those active in the window.

    Demand of a user at second t is the summed memoryUsed of its queries running at t. All series are then
    scaled by one common factor so the mean demand over users and quanta equals FAIR_SHARE slices, and rounded
    up. With normalize="per_user" each series is scaled on its own to mean FAIR_SHARE (equal average demand, the
    setting of the paper's long-term fairness argument). Returns None when fewer than n_users warehouses are active.
    """
    end_s = start_s + n_quanta
    raw = {}
    for w, a, b, m in queries:
        if b <= start_s or a >= end_s or m <= 0:
            continue
        series = raw.setdefault(w, [0.0] * n_quanta)
        lo = max(0, int(math.floor(a - start_s)))
        hi = min(n_quanta, int(math.ceil(b - start_s)))
        for t in range(lo, max(hi, lo + 1)):
            series[t] += m
    if len(raw) < n_users:
        return None
    rng = random.Random(seed)
    chosen = rng.sample(sorted(raw), n_users)
    if normalize == "per_user":
        return {w: [math.ceil(x * FAIR_SHARE * n_quanta / sum(raw[w])) for x in raw[w]] for w in chosen}
    total = sum(sum(raw[w]) for w in chosen)
    scale = FAIR_SHARE * n_users * n_quanta / total
    return {w: [math.ceil(x * scale) for x in raw[w]] for w in chosen}


def run_schemes(demands, alpha=0.5, init_credits=INIT_CREDITS):
    shared = int(round(N_USERS * (1 - alpha) * FAIR_SHARE))
    return {
        "strict": StaticAllocator(demands, CAPACITY).compute(),
        "maxmin": MaxMinAllocator(demands, CAPACITY).compute(),
        "karma": Allocator(demands, CAPACITY, init_credits, public_blocks=shared).compute(),
    }


def metrics(demands, allocations):
    """Welfare = useful allocation / demand per user; fairness = min welfare / max welfare; usage of capacity."""
    welfare = []
    useful_total = 0
    for u, d in demands.items():
        useful = sum(min(a, x) for a, x in zip(allocations[u], d))
        useful_total += useful
        if sum(d) > 0:
            welfare.append(useful / sum(d))
    n_quanta = len(next(iter(demands.values())))
    return {
        "fairness": min(welfare) / max(welfare),
        "usage": useful_total / (CAPACITY * n_quanta),
        "users_with_demand": len(welfare),
    }


def window_starts(first_day, last_day, hours=range(24)):
    """Hour-aligned window starts (UTC) from first_day 00:00 up to and including last_day 00:00."""
    a = datetime.fromisoformat(first_day + "T00:00:00+00:00").timestamp()
    b = datetime.fromisoformat(last_day + "T00:00:00+00:00").timestamp()
    out = []
    t = a
    while t <= b:
        if datetime.fromtimestamp(t, timezone.utc).hour in hours:
            out.append(t)
        t += 3600
    return out
