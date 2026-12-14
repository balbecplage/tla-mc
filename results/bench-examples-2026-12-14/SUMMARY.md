# tlaplus/Examples benchmark, 2026-12-14

The [2026-12-12 benchmark](../bench-examples-2026-12-12/SUMMARY.md) again, on tla-mc
0.4.3: the same seven models on the same **Apple M1** (4 performance + 4 efficiency
cores, 8 GB, macOS 26.3.1), TLC beside it. Each run once per checker, sequentially.
Wall time includes process start (and the JVM's).

| checker | version | how it was run |
|---|---|---|
| TLC | 1.8.0 (the jar of 2026-12-12), Java 25.0.1, `-XX:+UseParallelGC` | as on 2026-12-12 |
| tla-mc interpreter | 0.4.3 (`5748c06`), rustc 1.99.0 | as on 2026-12-12 |
| tla-mc compiled | the same | as on 2026-12-12 |

Examples is at `bce9f21` and CommunityModules at `1805e9d`. The harness is
2026-12-12's (`../bench-examples-2026-12-12/bench.py`, `repeat.py`, `table.py`);
`run.jsonl` its records, `logs/` every run's output.

## Results (seconds; every count matched the manifest's distinct states)

| model | distinct | TLC 1w | tla-mc interp 1w | tla-mc compiled 1w | TLC 8w | tla-mc interp 8w | tla-mc compiled 8w | build | compiled vs TLC, 8w |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SlushSmall | 274,678 | 6.45 | 2.08 | 1.18 | 2.59 | 0.89 | 0.22 | 20.7 | 11.8× |
| EWD998PCal | 321,370 | 29.19 | 22.65 | 6.51 | 7.41 | 7.36 | 1.37 | 21.8 | 5.4× |
| MCbtree | 374,727 | 31.02 | 2.86 | 1.78 | 7.93 | 0.77 | 0.31 | 22.0 | 25.6× |
| CoffeeCan1000Beans | 501,500 | 37.52 | 3.99 | 3.58 | 25.13 | 2.55 | 2.28 | 19.9 | 11.0× |
| MCBakery | 655,200 | 7.36 | 5.75 | 2.33 | 5.62 | 4.76 | 1.48 | 23.0 | 3.8× |
| MCLamportMutex | 724,274 | 11.81 | 6.77 | 3.69 | 4.89 | 2.78 | 0.78 | 21.3 | 6.3× |
| PaxosCommit | 1,321,761 | 134.33 | 37.72 | 19.66 | 27.77 | 9.77 | 4.58 | 21.1 | 6.1× |

Geometric-mean speedup of tla-mc over TLC: compiled **6.1×** at 1 worker
(3.2–17.4×) and **8.2×** at 8 (3.8–25.6×); interpreter **3.2×** (1.3–10.8×) and
**2.9×** (1.0–10.3×).

## Against 2026-12-12 (tla-mc 0.4.2)

That day's time over today's:

| model | interp 1w | compiled 1w | interp 8w | compiled 8w | TLC 1w | TLC 8w |
|---|---:|---:|---:|---:|---:|---:|
| SlushSmall | 1.01 | 1.08 | 1.08 | 1.00 | 0.95 | 1.03 |
| EWD998PCal | 1.00 | 1.84 | 1.00 | 2.01 | 1.01 | 0.97 |
| MCbtree | 1.02 | 1.02 | 1.05 | 1.06 | 1.01 | 0.95 |
| CoffeeCan1000Beans | 1.06 | 1.00 | 1.04 | 1.05 | 1.02 | 0.97 |
| MCBakery | 1.00 | 1.34 | 1.02 | 1.51 | 1.03 | 1.02 |
| MCLamportMutex | 1.04 | 1.09 | 1.01 | 1.10 | 1.01 | 0.97 |
| PaxosCommit | 1.15 | 1.44 | 1.14 | 1.53 | 0.99 | 0.98 |
| geometric mean | 1.04 | 1.23 | 1.05 | 1.28 | 1.00 | 0.98 |

- **TLC is the control**: the same jar, and 12 of its 14 times within 3% of
  12-12's. So the machine ran as it did that day, and the tla-mc columns show
  what 0.4.3 changed.
- **Compiled checkers gained**, 1.23× at 1 worker and 1.28× at 8: a function
  keeps its hash and is built without copying its domain
  ([#22](https://github.com/ddalton/tla-mc/pull/22)). EWD998PCal 2.0×,
  PaxosCommit and MCBakery 1.5× at 8 workers.
- The interpreter is 4–5% faster, PaxosCommit 14–15%.

## A second pass

`repeat.py` ran the three tla-mc columns of the README's table again right after
(`repeat.jsonl`, `logs-repeat/`). Every count was the same. Second pass over first:

- 8 workers, interpreted and compiled: 0.98–1.12.
- compiled, 1 worker: 0.75–0.98. In the first pass that run is each binary's
  first after its build, as on 12-12.

The machine's one-minute load was 9.5 to 16.7 through the first pass (1.9 to 5.8
on 12-12), with Spotlight indexing at one to two cores; TLC's times say it cost
little. The tables above are the first pass.
