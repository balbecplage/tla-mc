#!/usr/bin/env python3
"""Print the benchmark table and geometric means from bench.py's records. Usage: table.py RUN.jsonl [OLD.jsonl...]"""
import json, math, sys

def load(paths):
    t = {}
    for p in paths:
        for l in open(p):
            r = json.loads(l)
            t[(r["spec"], r["checker"], r["workers"])] = r
    return t

t = load(sys.argv[1:2])
specs = []
for (s, c, w) in t:
    if s not in specs:
        specs.append(s)
cols = [("TLC", 1), ("tla-mc interp", 1), ("tla-mc compiled", 1), ("TLC", 8), ("tla-mc interp", 8), ("tla-mc compiled", 8), ("tla-mc compile", 0)]
print("| model | distinct | " + " | ".join(f"{c} {w}w" if w else "build" for c, w in cols) + " | vs TLC (8) |")
for s in specs:
    row, ok = [], True
    for c, w in cols:
        r = t.get((s, c, w))
        if r is None:
            row.append("-"); continue
        if w and (r["verdict"] != "holds" or r["distinct"] != r["want"]):
            ok = False
        row.append(f"{r['wall']:.2f}" if w else f"{r['wall']:.1f}")
    x = t[(s, "TLC", 8)]["wall"] / t[(s, "tla-mc compiled", 8)]["wall"]
    print(f"| {s} | {t[(s, 'TLC', 1)]['want']:,} | " + " | ".join(row) + f" | {x:.1f}x | {'' if ok else 'MISMATCH'}")
def gm(c, w):
    v = [t[(s, "TLC", w)]["wall"] / t[(s, c, w)]["wall"] for s in specs]
    return math.exp(sum(map(math.log, v)) / len(v)), min(v), max(v)
for c in ("tla-mc compiled", "tla-mc interp"):
    for w in (8, 1):
        g, lo, hi = gm(c, w)
        print(f"{c} at {w}: geometric mean {g:.2f}x over TLC ({lo:.1f}x-{hi:.1f}x)")
if len(sys.argv) > 2:
    o = load(sys.argv[2:])
    print("\nagainst the earlier run (earlier / now):")
    for c, w in cols[:-1]:
        v = [(s, o[(s, c, w)]["wall"] / t[(s, c, w)]["wall"]) for s in specs if (s, c, w) in o]
        if v:
            g = math.exp(sum(math.log(x) for _, x in v) / len(v))
            print(f"  {c} {w}w: {g:.2f}x  " + "  ".join(f"{s}:{x:.2f}" for s, x in v))
print("max load1 seen:", max(r.get("load1", 0) for r in t.values()))
