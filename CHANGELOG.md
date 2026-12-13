# Changelog

What each release changed and how it was checked, newest first. From 0.2.1 on,
each release also passed the pull-request gate ([`gate/`](gate/README.md)): the
tests, the gate's Examples models (114, and 117 from 0.4.0) and the 343 flint
entries.

**0.4.2** (2026-12-07): a cluster node bounds what it holds of the states its
peers send ([#15](https://github.com/ddalton/tla-mc/issues/15),
[#16](https://github.com/ddalton/tla-mc/pull/16)).

- A node behind its peers kept them all in memory until it ran out, and the
  search was lost. Past `-inbox-mem` they now go to a file in its metadir.
- One machine is unchanged.
- On 25 nodes, a model of 606 M distinct states gave one machine's counts three
  ways: with the default, with one node held to 2 CPUs, and with every frame
  through the files (367 GB).

**0.4.1** (2026-12-02): two fixes to the load
([#12](https://github.com/ddalton/tla-mc/issues/12),
[#13](https://github.com/ddalton/tla-mc/pull/13),
[#14](https://github.com/ddalton/tla-mc/pull/14)).

- With operators that call each other, one of them reading a variable, a caller
  was taken for a constant and evaluated with no state: a crash since 0.1.0.
- A chain of `LET`s that each use the one before twice, as Quint's output has,
  took 2^depth steps to load, or to start the search behind a `VIEW` or a
  fairness subscript.
- Each is now one walk, linear in the spec. Every model that loaded before
  generates the same code.

**0.4.0** (2026-11-30): Quint's TLA+ output, as `quint compile` writes it
([#9](https://github.com/ddalton/tla-mc/issues/9),
[#10](https://github.com/ddalton/tla-mc/pull/10)).

- New: Apalache's `:=` and folds; a `LET RECURSIVE` operator that sees the `LET`
  operators and operator arguments around it; a `LET` operator used as an action
  expanded there, as TLC does.
- Integer arithmetic is checked: an overflow is an error, as in TLC, where it
  wrapped.
- Of Quint 0.33.1's README examples, the 29 example/cfg pairs TLC finishes give
  its verdict and distinct count on all three engines.
- Every model that loaded before generates the same code but for the checked `+`,
  `-` and negation, and runs as fast: within 2% either way on four Examples
  models, interpreted and compiled.
- Three Examples models are newly accepted: the gate goes from 114 to 117.

**0.3.0** (2026-11-06): `-cluster`, one search over several machines
([#8](https://github.com/ddalton/tla-mc/pull/8)).

- One machine is unchanged: the same counts and, within 0.6%, the same times.
- On three local nodes, the 84 gate models without liveness give one machine's
  verdict: counts exact where they hold, counterexamples as long where they fail.
  The 30 with liveness are refused.

**0.2.2** (2026-10-31): an `EXCEPT` changes the entry in place when nothing else
holds the function ([#7](https://github.com/ddalton/tla-mc/pull/7)).

- Before, it copied the whole function once per clause.
- Every verdict and count is the same.
- 1.30–1.35× faster on lean's models compiled at 192 workers, and 1.25–1.4× on
  the M1; flint's unchanged.

**0.2.1** (2026-10-30): an `ENABLED` invariant no longer crashes the load.

- An invariant that is `ENABLED` of an action and names no variable itself is
  evaluated in each state, not once at load, where it crashed.
- Nothing changes for a model that loaded before.
- The gate's Examples models go from 113 to 114, DiningPhilosophers.cfg the new
  one.

**0.2.0** (2026-10-29): the performance series, and tabs counted as SANY does.

- 1.1–3.5× faster on flint's models at 8 workers. The queue format is new, so
  0.1.2 checkpoints are refused.
- Side by side with 0.1.2 on the 343 fast gate entries, the 8 slowest exact-count
  models and 4 through `-compile`: every verdict the same, every exact count
  equal
  ([`results/validation-2026-10-29/`](results/validation-2026-10-29/SUMMARY.md)).
- Then the full gate on 192 cores, 0.1.2 beside it: the 412 fast entries
  interpreted, the 34 slow ones compiled at 192 workers. The same 443 decided,
  every one with the gate's verdict and 0.1.2's, every exact count TLC's but the
  two `SYMMETRY` + `VIEW` worlds
  ([`results/validation-2026-10-30/`](results/validation-2026-10-30/SUMMARY.md)).
- On that run, geometric means: 2.0× faster on flint's models and 1.2× on lean's
  interpreted, 1.6× and 1.4× compiled. Peak memory is up 24–48%.

**0.1.2** (2026-10-12): a cache, memory-default and exit-code fix; no change to
evaluation.

- Re-run on the 343 gate entries that take under 5 s, plus 10 through
  `-compile`: every verdict the same, and every must-hold and liveness count
  ([`results/validation-2026-10-12/`](results/validation-2026-10-12/SUMMARY.md)).

**0.1.0, 0.1.1** (2026-10-07): the first releases, validated in full against TLC
on flint's gate and tlaplus/Examples
([`results/validation-2026-10-07/`](results/validation-2026-10-07/SUMMARY.md)).
