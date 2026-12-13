# tlaplus/Examples benchmark, 2026-12-12

The [2026-10-07 benchmark](../bench-examples-2026-10-07/SUMMARY.md) again, on tla-mc
0.4.2: the same seven models on the same **Apple M1** (4 performance + 4 efficiency
cores, 8 GB, macOS 26.3.1), TLC beside it. Each run once per checker, sequentially.
Wall time includes process start (and the JVM's). The other Rust checkers were not
run again.

| checker | version | how it was run |
|---|---|---|
| TLC | 1.8.0 (`tla2tools.jar` built 2026-12-12), Java 25.0.1, `-XX:+UseParallelGC` | `-workers N -config X.cfg X.tla`; CommunityModules-deps.jar and TLAPS.tla on the path where a spec needs them |
| tla-mc interpreter | 0.4.2 (`980693b`), rustc 1.99.0 | `-workers N -config X.cfg X.tla` (`-lib` CommunityModules) |
| tla-mc compiled | the same | `-codegen`, `cargo build --release` in a target directory of its own (timed separately), the binary run like the interpreter |

Examples is at `bce9f21` and CommunityModules at `1805e9d`, the commits the
pull-request gate pins. `bench.py` is the harness (10-07's without the other
checkers), `run.jsonl` its records, `logs/` every run's output.

## Results (seconds; every count matched the manifest's distinct states)

| model | distinct | TLC 1w | tla-mc interp 1w | tla-mc compiled 1w | TLC 8w | tla-mc interp 8w | tla-mc compiled 8w | build | compiled vs TLC, 8w |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SlushSmall | 274,678 | 6.14 | 2.11 | 1.27 | 2.66 | 0.96 | 0.22 | 20.1 | 12.1× |
| EWD998PCal | 321,370 | 29.47 | 22.68 | 12.01 | 7.17 | 7.33 | 2.75 | 21.3 | 2.6× |
| MCbtree | 374,727 | 31.31 | 2.92 | 1.82 | 7.53 | 0.81 | 0.33 | 22.1 | 22.8× |
| CoffeeCan1000Beans | 501,500 | 38.42 | 4.21 | 3.57 | 24.49 | 2.66 | 2.39 | 19.6 | 10.2× |
| MCBakery | 655,200 | 7.57 | 5.77 | 3.13 | 5.76 | 4.85 | 2.24 | 24.4 | 2.6× |
| MCLamportMutex | 724,274 | 11.97 | 7.02 | 4.02 | 4.72 | 2.80 | 0.86 | 20.9 | 5.5× |
| PaxosCommit | 1,321,761 | 133.17 | 43.45 | 28.33 | 27.35 | 11.11 | 6.99 | 20.2 | 3.9× |

Geometric-mean speedup of tla-mc over TLC: compiled **5.0×** at 1 worker
(2.4–17.2×) and **6.3×** at 8 (2.6–22.8×); interpreter **3.1×** (1.3–10.7×) and
**2.7×** (1.0–9.3×). `table.py run.jsonl` prints the table and the means.

## Against 2026-10-07 (tla-mc 0.1.0)

That day's time over today's:

| model | interp 1w | compiled 1w | interp 8w | compiled 8w | TLC 1w | TLC 8w |
|---|---:|---:|---:|---:|---:|---:|
| SlushSmall | 1.42 | 1.55 | 1.03 | 1.64 | 1.01 | 0.97 |
| EWD998PCal | 1.15 | 1.18 | 1.10 | 1.19 | 1.00 | 1.04 |
| MCbtree | 5.75 | 6.34 | 7.48 | 7.70 | 0.98 | 0.97 |
| CoffeeCan1000Beans | 0.96 | 1.04 | 0.88 | 0.89 | 1.01 | 1.03 |
| MCBakery | 1.22 | 1.17 | 1.20 | 1.18 | 1.05 | 1.02 |
| MCLamportMutex | 1.59 | 1.60 | 1.29 | 1.51 | 1.18 | 1.01 |
| PaxosCommit | 1.25 | 1.27 | 1.29 | 1.33 | 1.01 | 1.14 |
| geometric mean | 1.55 | 1.61 | 1.47 | 1.64 | 1.03 | 1.02 |

- **TLC is the control.** Its jar is two months newer, and 12 of its 14 times are
  within 5% of 10-07's. So the machine ran as it did that day, and the tla-mc
  columns show what 0.2.0 to 0.4.2 changed.
- **MCbtree gained most**, 6–8×.
- **CoffeeCan1000Beans is 12% slower at 8 workers** than on 0.1.0 (2.39 s against
  2.12 s compiled), and the second pass below gives 2.39 s again. Its liveness
  phases take as long as before, so the time went to the search. Not looked into.

## What bounds two of the models

CoffeeCan1000Beans and MCBakery report depth 1: every state is an initial state.
tla-mc enumerates `Init` on one thread, so more workers add little (MCBakery 3.13 s
at 1 worker, 2.24 s at 8). At 1 worker MCBakery's one level takes 0.71 s of the
2.81 s the checker reports (`TLAMC_LEVEL_PROFILE=1`). TLC gains little there too
(7.57 s and 5.76 s).

## A second pass

`repeat.py` ran the three tla-mc columns of the README's table again right after
(`repeat.jsonl`, `logs-repeat/`). Every count was the same. Second pass over first:

- 8 workers, interpreted and compiled: 0.97–1.12.
- compiled, 1 worker: 0.74–0.98, each 0.25–0.6 s less. In the first pass that run
  is each binary's first after its build.

Another session was working on the machine during both passes. The tables above
are the first pass.

## The Examples count

`refused-recheck.txt`: the 60 models 0.2.0 refused on
[2026-10-30](../validation-2026-10-30/SUMMARY.md), through 0.4.2
(`scripts/examples-gate.py`, 4 workers). Three now give their manifests' results
(MCKVsnap, TransitiveClosure, EWD998Small, the three 0.4.0 added to the gate), and
57 are still refused. With DiningPhilosophers.cfg (0.2.1), tla-mc accepts 128 of the
191 exhaustive-search models.
