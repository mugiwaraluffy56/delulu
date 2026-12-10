# Lever: subtract — "delete half the codebase without breaking anything"

Goal: remove complexity, not behaviour. The metric is what a reader must understand, not
raw line count — so no "lines deleted" KPI.

## Baseline
- `tokei` (or `cloc`) per directory, dependency count, number of public exports, test count
  and wall time. Save to `bench/subtract-baseline.txt`.
- Prove the net catches breakage: `scripts/redcheck.py` with mutations in the areas you plan
  to cut. Areas where the suite stays green are not safe to cut until you add tests.

## Where the fat is
- **Dead code**: unreferenced functions/files/flags. Tools: `knip`/`ts-prune` (JS/TS),
  `vulture` (Python), `deadcode` (Go), `cargo udeps`/`-W dead_code` (Rust), coverage reports.
- **Duplicates**: two implementations of the same thing — keep the better-tested one.
- **Speculative generality**: interfaces with one implementation, config nobody sets, plugin
  systems with one plugin, wrappers that only forward.
- **Dependencies**: libraries used for one function the stdlib already has.
- **Expired flags / dead branches**: feature flags permanently on/off, migration shims done.

## Chesterton's fence (before every deletion)
For each candidate, check and note in the commit message:
1. Static references: `rg -n '<name>'` including strings, configs, templates, SQL, docs.
2. Dynamic references: reflection, `getattr`, string-built imports, DI containers, routes,
   serializers, ORM hooks, CLI entry points, `package.json`/`pyproject` scripts.
3. Out-of-process callers: cron/background jobs, other services, public API/SDK consumers,
   database triggers.
4. History: `git log -S '<name>' --oneline` and blame — was it added to fix an incident?
If any check is uncertain, leave it and list it under "Not verified" instead.

## Execution
- One cohesive deletion per commit; run full tests + red check + build + lint each time.
- Public API removals need explicit user approval — list them, don't do them.
- Report: complexity removed (files, LOC, deps, exports) *and* behaviour preserved (tests,
  red check, diffed outputs).
