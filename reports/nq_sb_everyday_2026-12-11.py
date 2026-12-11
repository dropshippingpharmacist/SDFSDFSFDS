"""Silver Bullet every day: the first 1m FVG whose 3rd candle closes 10:00-10:59 ET (candle 1 from 09:59), limit at its
near edge until 11:00, stop beyond candle 1 (+buf), target k x risk; min gap g pts. Same data / costs / periods as run.py."""
import sys, json, itertools
from datetime import time as T, date
sys.path.insert(0, "/tmp/claude-0/-home-user-SDFSDFSFDS/7386de33-0325-55e5-982c-d60299c49c09/scratchpad/nqwin")
exec(open(sys.argv[1]).read().split("# ---------------- strategies")[0])

def sb(d, p):
    gmin, rr, buf, edge = p
    r = info[d]["r"]
    for i in range(2, len(r)):
        c1, c3 = r[i - 2], r[i]
        if c1.t.time() < T(9, 59): continue
        if c3.t.time() > T(10, 59): return None
        bull, bear = c3.l > c1.h, c3.h < c1.l
        if not (bull or bear): continue
        top, bot = (c3.l, c1.h) if bull else (c1.l, c3.h)
        if top - bot < gmin: return None             # first gap too small: no trade that day (CJ)
        long = bull
        e = top if edge == "near" else (top + bot) / 2
        if not long: e = bot if edge == "near" else (top + bot) / 2
        stop = c1.l - buf if long else c1.h + buf
        risk = abs(e - stop)
        tgt = e + rr * risk if long else e - rr * risk
        for j in range(i + 1, len(r)):
            b = r[j]
            if b.t.time() >= T(11, 0): return None
            if (b.l <= stop) if long else (b.h >= stop): return None
            if (b.l <= e) if long else (b.h >= e):
                return walk(r, j + 1, long, e, stop, tgt) if j + 1 < len(r) else None
        return None
    return None

rows = []
for p in itertools.product([0, 2, 5], [0.5, 0.75, 1.0, 1.5, 2.0, 3.0], [0.25, 5, 10], ["near", "ce"]):
    per = {"P1": [], "P2": [], "P3": []}
    for d in DAYS:
        x = sb(d, p)
        if x: per[period(d)].append(x)
    out = {"p": [str(v) for v in p]}
    for P, xs in per.items():
        nd = sum(1 for d in DAYS if period(d) == P); w = sum(1 for r_, _ in xs if r_ > 0)
        out[P] = {"n": len(xs), "cov": round(len(xs) / nd, 2), "win": round(w / len(xs), 3) if xs else 0, "net": round(sum(r_ for r_, _ in xs), 1)}
    rows.append(out)
json.dump(rows, open(sys.argv[2], "w"))
ok = [r for r in rows if all(r[P]["net"] > 0 for P in ("P1", "P2", "P3"))]
print(len(rows), "variants,", len(ok), "positive in all 3")
for r in sorted(ok, key=lambda r: min(r[P]["win"] for P in ("P1", "P2", "P3")), reverse=True)[:12]:
    print(r["p"], " | ".join(f"{P} n{r[P]['n']} cov{r[P]['cov']} win{r[P]['win']} net{r[P]['net']}" for P in ("P1", "P2", "P3")))
