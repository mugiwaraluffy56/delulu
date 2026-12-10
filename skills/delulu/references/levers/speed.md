# Lever: speed — "make this 100x faster"

Goal: find the performance floor, not the first cheap win.

## Baseline (do this before any idea)
- Pick the user-visible metric (request latency, job wall time, CI time, startup, memory)
  and the realistic workload (production-size input, real data shape, not a toy).
- Build in release/production mode. A dev build baseline inflates every later "win".
- `python3 <skill-dir>/scripts/bench.py --runs 20 --warmup 3 --label baseline --out bench/baseline.json -- <cmd>`
  For cold starts use `--warmup 0` and clear caches between runs yourself (`--setup "<cmd>"`).
  For fast functions (<50 ms), subprocess startup dominates `bench.py` wall time — time an
  internal N-iteration loop inside a benchmark script (and still report end-to-end process time).
- Record machine, build flags, input size, cold/warm in the contract.

## Find where time goes
- Profile, don't guess: `py-spy`/`cProfile`, `perf`, `pprof`, Chrome/Node `--cpu-prof`,
  `EXPLAIN ANALYZE`, `hyperfine` on sub-steps, CI step timings.
- Compute the theoretical floor: bytes that must be read, rows that must be touched, network
  round trips that must happen. The gap between floor and current is your search space.

## Moves, ranked by typical magnitude
1. **Don't do the work** — skip it, memoize with correct invalidation, precompute at build
   time, push filtering into the data source, short-circuit early.
2. **Algorithmic** — O(n²) → O(n log n)/O(n): nested loops over lists → hash maps/sets,
   repeated scans → index, sort once, sliding windows.
3. **Batching / I/O shape** — N+1 queries → one query, chatty RPC → bulk, sync → concurrent,
   many small writes → buffered.
4. **Data layout** — avoid copies/serialization round trips, streaming over materializing,
   columnar/struct-of-arrays for hot loops, smaller types.
5. **Parallelism** — only after 1–4; it multiplies by core count at best.
6. **Micro-tuning** — last. This is where tame prompts start and stop.

## Measuring a candidate
- `bench.py ... --label exp-N --out bench/exp-N.json --compare bench/baseline.json`
- Same input, same build, same machine, ≥10 runs. Report median and p95 ratio; if spreads
  overlap, it's noise, not a win.
- Outputs must be byte-identical (or within a stated tolerance) to baseline outputs on the
  same input — diff them, don't eyeball them. Hash the realistic workload's output once
  before changing anything and compare every experiment against it.
- Add the oracle differential test (SKILL.md §4) before the first rewrite. Fast rewrites
  most often break on: duplicate keys, tie ordering/sort stability, float summation order,
  empty inputs, and *when/which* exception is raised for bad input.
- Watch for new input constraints the rewrite introduces (e.g. ids must now be hashable,
  generators consumed twice) and list them in the report.

## Cheats to refuse
Warm cache vs cold baseline · smaller input · dropping validation/logging that callers rely
on · removing error handling · comparing against a debug build · measuring once.
