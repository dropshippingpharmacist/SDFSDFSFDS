"""NQ: the highest win rate with a trade every day. Simple daily setups on real CME NQ 1m (volume-rolled,
back-adjusted, Apr 2025 - Nov 2026), one trade a day (first signal), exit at target / stop / 15:55 ET, both hit in
the same minute = stop (worst case), cost 1.0 NQ point a trade. Chosen on P2 (Dec 2025 - May 2026) only, checked on
P1 (Apr - Nov 2025) and P3 (Jun - Nov 2026)."""
import sys, json, itertools
from datetime import time as T, timedelta
from collections import defaultdict
sys.path.insert(0, "/home/user/tct-nq-bot")
from tctnq.data import load_months

COST = 1.0
months = [(2025, m) for m in range(4, 13)] + [(2026, m) for m in range(1, 12)]
bars = load_months("NQ", months)
days = defaultdict(list)
for b in bars:
    days[b.t.date()].append(b)
keys = sorted(days)


def rth(d):
    return [b for b in days[d] if T(9, 30) <= b.t.time() < T(16, 0)]


def onight(d, prev):
    """18:00 ET of the previous session day -> 09:30 today."""
    out = [b for b in days[d] if b.t.time() < T(9, 30)]
    if prev:
        out = [b for b in days[prev] if b.t.time() >= T(18, 0)] + out
    return out


info = {}
prev = None
for d in keys:
    r = rth(d)
    if len(r) < 300:          # holidays / half days out
        prev = d if r else prev
        continue
    on = onight(d, prev)
    pr = rth(prev) if prev else []
    info[d] = {"r": r, "on": on, "pdh": max(b.h for b in pr) if pr else None, "pdl": min(b.l for b in pr) if pr else None,
               "pdc": pr[-1].c if pr else None, "onh": max(b.h for b in on) if on else None,
               "onl": min(b.l for b in on) if on else None}
    prev = d
DAYS = [d for d in sorted(info) if info[d]["pdh"] is not None and info[d]["onh"] is not None]


def period(d):
    from datetime import date
    return "P1" if d < date(2025, 12, 1) else "P2" if d < date(2026, 6, 1) else "P3"


def walk(r, i, long, entry, stop, tgt):
    """from bar i (entry at its open or given price) -> (R net of cost, outcome)."""
    risk = abs(entry - stop)
    if risk <= 0:
        return None
    for b in r[i:]:
        if b.t.time() >= T(15, 55):
            px = b.o
            return ((px - entry) * (1 if long else -1) - COST) / risk, "time"
        hs = (b.l <= stop) if long else (b.h >= stop)
        ht = (b.h >= tgt) if long else (b.l <= tgt)
        if hs:
            return (-(risk) - COST) / risk, "stop"
        if ht:
            return (abs(tgt - entry) - COST) / risk, "target"
    px = r[-1].c
    return ((px - entry) * (1 if long else -1) - COST) / risk, "time"


# ---------------- strategies: f(d, params) -> (R, outcome) or None (no trade that day)
def s_orb(d, p):
    n, stopk, rr = p
    r = info[d]["r"]
    orr = r[:n]; hi, lo = max(b.h for b in orr), min(b.l for b in orr)
    for i in range(n, len(r) - 1):
        b = r[i]
        if b.t.time() >= T(12, 0):
            return None
        if b.c > hi or b.c < lo:
            long = b.c > hi
            e = r[i + 1].o
            mid = (hi + lo) / 2
            stop = (lo if long else hi) if stopk == "far" else mid
            risk = abs(e - stop)
            if risk < 5:
                return None
            tgt = e + rr * risk if long else e - rr * risk
            return walk(r, i + 1, long, e, stop, tgt)
    return None


def s_fade(d, p):
    """at 10:00 trade against the first 30 minutes; stop / target in points."""
    at, sp, tp, follow = p
    r = info[d]["r"]
    k = next(i for i, b in enumerate(r) if b.t.time() >= at)
    move = r[k - 1].c - r[0].o
    if move == 0:
        return None
    long = (move < 0) if not follow else (move > 0)
    e = r[k].o
    return walk(r, k, long, e, e - sp if long else e + sp, e + tp if long else e - tp)


def s_sweep(d, p):
    """first sweep of the prior-day / overnight high or low in RTH, closing back inside -> fade it.
    stop = the sweep extreme + buf; target = k x risk."""
    lvl, buf, rr, until = p
    I = info[d]; r = I["r"]
    hi = I["pdh"] if lvl == "pd" else I["onh"]; lo = I["pdl"] if lvl == "pd" else I["onl"]
    ext_h = ext_l = None
    for i in range(len(r) - 1):
        b = r[i]
        if b.t.time() >= until:
            return None
        if b.h > hi:
            ext_h = max(ext_h or b.h, b.h)
        if b.l < lo:
            ext_l = min(ext_l or b.l, b.l)
        if ext_h is not None and b.c < hi:
            e = r[i + 1].o; stop = ext_h + buf
            if stop - e < 4: return None
            return walk(r, i + 1, False, e, stop, e - rr * (stop - e))
        if ext_l is not None and b.c > lo:
            e = r[i + 1].o; stop = ext_l - buf
            if e - stop < 4: return None
            return walk(r, i + 1, True, e, stop, e + rr * (e - stop))
    return None


def s_gap(d, p):
    """gap from the prior close: trade toward it at the open; target = frac of the gap, stop = k x gap."""
    gmin, frac, k = p
    I = info[d]; r = I["r"]
    e = r[0].o; gap = e - I["pdc"]
    if abs(gap) < gmin:
        return None
    long = gap < 0
    tgt = e - frac * gap
    stop = e + k * gap
    return walk(r, 0, long, e, stop, tgt)


GRIDS = {
    "orb": (s_orb, list(itertools.product([5, 15, 30], ["far", "mid"], [0.3, 0.5, 0.75, 1.0, 1.5, 2.0]))),
    "fade": (s_fade, list(itertools.product([T(10, 0), T(10, 30)], [20, 40, 60, 80, 120], [10, 15, 20, 30, 40, 60],
                                            [False, True]))),
    "sweep": (s_sweep, list(itertools.product(["pd", "on"], [2, 5, 10], [0.5, 0.75, 1.0, 1.5, 2.0, 3.0],
                                              [T(11, 0), T(12, 0), T(15, 0)]))),
    "gap": (s_gap, list(itertools.product([10, 25, 50], [0.5, 0.75, 1.0], [0.5, 1.0, 1.5, 2.0]))),
}

rows = []
for name, (fn, grid) in GRIDS.items():
    for p in grid:
        per = defaultdict(list)
        for d in DAYS:
            try:
                x = fn(d, p)
            except StopIteration:
                x = None
            if x:
                per[period(d)].append(x)
        out = {"name": name, "p": [str(v) for v in p]}
        for P in ("P1", "P2", "P3"):
            xs = per[P]; nd = sum(1 for d in DAYS if period(d) == P)
            w = sum(1 for r_, _ in xs if r_ > 0)
            out[P] = {"n": len(xs), "days": nd, "cov": round(len(xs) / nd, 3), "win": round(w / len(xs), 3) if xs else 0,
                      "net": round(sum(r_ for r_, _ in xs), 1), "avg": round(sum(r_ for r_, _ in xs) / len(xs), 3) if xs else 0}
        rows.append(out)
json.dump(rows, open(sys.argv[1], "w"), indent=0)
print(len(DAYS), "days;", len(rows), "variants")
