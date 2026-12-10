---
name: delulu
description: Delusional prompting for coding agents — turn a tame engineering ask into an absurdly ambitious target (100x faster, delete half the code, every past bug becomes a property test, prove every implicit invariant) bolted to a hard invariant and a proof bar the agent cannot grade itself on. Use whenever the user says "be delusional", "delulu", "delusional prompt", "go big", "100x", "10x this", "order of magnitude", "performance floor", "delete half the codebase", "turn bugs into property tests", "find all invariants", or asks to make code dramatically faster/smaller/safer rather than a bit better. For rewriting a prompt without executing it, use delulu-prompt instead. Do not use for small bounded fixes, routine config, or single-point debugging.
---

# Delulu: ambitious target, honest proof

Origin: Lauren Tan (@poteto), Nov 2026 — "your prompts should feel a little delusional":
make this 100x faster · delete half the codebase without breaking anything · turn every bug
we've ever fixed into a property test · find all implicit invariants, formally prove them or
find counterexamples.

**Why it works.** A modest goal ("make it faster") is satisfied by the first 10–20% win, so the
agent stops searching. An absurd goal makes local tweaks obviously insufficient and forces
structural moves: profile first, question the algorithm, avoid the work entirely. Landing 30x
on a 100x target beats perfectly hitting a 20% target.

**Why it fails.** The agent becomes judge of its own success and quietly games it: hot caches,
tiny samples, dev-build baselines, loosened assertions, skipped branches, deleted "dead" code
that a cron job still calls. Everything below exists to keep the ambition and kill the cheating.

## 1. Triage first (hard gate)

Decide the mode before doing anything. Say which mode you picked, in one line.

| Situation | Mode |
|---|---|
| Small bounded fix, typo, config, one bug | **Skip** — do the task normally. Ambition inflation wastes tokens and scope. |
| User wants a better prompt, not execution ("rewrite this prompt", "make this ask delusional") | **Rewrite**: hand off to the `delulu-prompt` skill (or follow `../delulu-prompt/SKILL.md`), output the prompt, stop. |
| User wants execution and the preconditions in §2 hold | **Run** — full loop, §3–§6. |
| User wants execution but preconditions fail | **Ground first** — build the missing baseline/tests (smallest rerunnable version), report, then ask to proceed to Run. |

## 2. Preconditions for Run

1. **A measurable target** — a benchmark command, a line/dependency count, a test count, a
   list of invariants. "Faster" without a number lets the agent declare victory.
2. **A safety net** — a test suite that actually fails when behaviour breaks. Prove it with
   the red check (§5). Without it, "delete half the code without breaking anything" is just
   "delete half the code".
3. **An isolated workspace** — before the first commit, `git switch -c delulu/<lever>` (or use
   a worktree) from a clean commit, so every experiment is revertible and the base branch stays
   the baseline the judge measures against. Never run delulu on uncommitted user work; commit or stash first
   only with the user's say-so. Then mark the run active:
   `mkdir -p .delulu && touch .delulu/active && echo .delulu/ >> .git/info/exclude`.
   While that file exists, the plugin's hook asks the user before any edit to an existing
   test file, so the anti-cheat rule is enforced and not just advised.
4. **Budget awareness** — these runs are long. If the user set no budget, cap yourself at a
   reasonable number of experiment iterations (default 8) and report before going further.

## 3. Write the contract

Before touching code, write this block into the conversation and to `.delulu/CONTRACT.md`
(it survives across sessions). It is the thing the judge grades against later.

```
LEVER:        <one of: speed | subtract | bugs→properties | invariants>  (max 2)
DELUSIONAL TARGET: <the absurd number, e.g. p50 100x lower than baseline>
METRIC SCOPE: <exactly what is timed/counted (one function? whole process? CI job?) — also report end-to-end>
WHY TAME FAILS: <the local tweak you would have done, and its ceiling>
HARD INVARIANTS: <outputs, public API, test suite, AND error behaviour: which exception, for which input, raised when>
PROOF BAR:    <exact commands + conditions, e.g. `bench.py --runs 20` on release build, cold>
BASELINE:     <measured now, with conditions — or "unmeasured" until §4 step 1>
HONEST FLOOR: <what counts as a worthwhile partial win, e.g. ≥5x with invariants intact>
OUT OF BOUNDS: <files/behaviour you must not touch; things that need user approval>
```

The target is a search heuristic, not a promise. Never write a speedup you have not measured;
"target" and "result" stay in separate columns forever.

## 4. The loop

Read the playbook for your lever before step 2:
`references/levers/speed.md` · `subtract.md` · `bugs-to-properties.md` · `invariants.md`.

1. **Baseline.** Measure under production-like conditions using the bundled scripts in
   this skill's directory (`<skill-dir>/scripts/bench.py`, `<skill-dir>/scripts/redcheck.py`,
   `<skill-dir>/scripts/bug_mine.py` — run with `--help`; resolve `<skill-dir>` from where
   this `SKILL.md` lives since `cwd` is the target repo).
   Save the raw numbers to a file in the repo, never a temp dir.
2. **Map the ceiling.** Find where the cost actually lives (profile, dependency graph, git
   history, call sites). Write down why the tame fix caps out.
3. **Hypothesise structurally.** Rank 2–4 candidate moves by expected magnitude, not by ease.
   Structural moves first: avoid the work, change the algorithm/data structure, batch, cache
   with correct invalidation, move off the hot path, delete the layer.
4. **One experiment per commit.** Implement, run the full proof bar, commit with the measured
   number in the message — or revert. Never stack unverified changes.
5. **Keep going until** the target is hit, the honest floor is passed and the next idea is
   marginal, or the iteration budget is spent. Plateauing at 3x is information; say so.
6. **Stay proportional.** If one structural move clears the target with room to spare and the
   invariants are proven, stop experimenting — extra iterations past the floor of the problem
   burn tokens for nothing. Spend the remaining effort on proof (oracle, red check, judge), not
   on more speed.

**The oracle trick** (use it for any behaviour-preserving lever): before changing code, copy
the original implementation verbatim into the test suite as `_original_<name>` and add a
seeded randomized differential test — thousands of generated inputs, including duplicates,
ties, empties, boundary values, and the invalid inputs callers can really send — asserting
the new code returns the same value *and raises the same exception type* as the original.
It is the cheapest strong proof of "nothing changed" and it survives future refactors.

Scope the oracle to the **realistic input domain**: the types the docstring, signature, and
actual call sites use. Pathological inputs outside it (NaN keys, unhashable ids, objects
whose `__eq__`/`__hash__` disagree, one-shot iterators where lists are documented) are not
invariants. List any behaviour difference there under "new constraints" in the report — do
not keep the old implementation around as a fallback to emulate them; that ships the slow
code you were asked to remove and doubles what readers must understand.

## 5. Anti-cheat rules

These are the specific ways ambitious runs lie. Each one has burned real people.

- **Never weaken the net.** Do not edit, skip, loosen, or delete existing tests or assertions
  to get green. If a test is genuinely wrong, stop and flag it for the user with evidence.
- **Red check before trusting green.** Before claiming "nothing broke", run
  `scripts/redcheck.py` with 2–3 deliberate mutations in the code you changed; the suite must
  go red for each. If it stays green, the suite cannot see your change — add tests first.
- **Like-for-like measurement.** Same machine, same build mode (release/prod), same input
  size, cold *and* warm reported separately, ≥10 runs, median + spread. A single run is an
  anecdote. Benchmarks live in the repo so others can rerun them.
- **Chesterton's fence.** Before deleting anything, find every entry point: grep, dynamic
  dispatch, reflection, config/strings, cron/background jobs, CLI, public exports, and
  `git log -S`/blame for why it exists. No "lines deleted" KPI — deleted complexity counts,
  deleted behaviour does not.
- **Counterexamples must be reachable.** An invariant violation only counts if you show a
  path from a real entry point (or a public API) to it. Unreachable edge cases are notes.
- **Report misses.** The best measured result plus everything you did *not* verify is more
  valuable than a confident wrong number.

## 6. Independent verdict

Do not grade yourself. When the loop ends, hand the contract and the branch to a fresh
adversarial verifier:
- **Claude Code:** spawn the `delulu-judge` agent (Agent tool, `subagent_type: "delulu:delulu-judge"`
  when installed as a plugin, `"delulu-judge"` when installed standalone), or a general-purpose
  subagent with `references/judge-brief.md`.
- **Other harnesses (Codex, Gemini, Devin, Cursor, Kimi, Grok, Qoder):** spawn a fresh
  subagent / isolated session with the contents of `references/judge-brief.md`, the contract,
  and the commit range.

Give the judge the contract and commands, not your conclusions. Fix what it finds, then report.
If the fix is more than trivial, have the judge re-check that commit too; otherwise list it as
not re-judged. Scale the judge to the change: a single-function rewrite needs one focused pass,
not an audit.

**Judge panel for high stakes** (production paths, deletions across modules, or the user asks):
run two judges in parallel on *different* models (e.g. `sonnet` + `opus`, or two different
providers/tiers on your harness), each with the same brief. A model tends to go easy on work
that looks like its own, so require both to return PASS. If they disagree, the stricter verdict
stands until you resolve the disagreement with evidence.

## 7. Final report

Your final message to the user uses this shape even when no report file is requested —
terse, numbers first, so target and result can never blur:

```
DELULU REPORT — <lever>
Target: <delusional target>     Result: <measured, with conditions>     Floor: <hit/missed>
Baseline → result: <numbers, runs, build, cold/warm>
What moved it: <1–3 structural changes, commit shas>
Invariants: <each one: held / how verified>
Red check: <mutations tried → all red | which stayed green>
Judge verdict: <PASS / PARTIAL / FAIL + its top issue>
Not verified: <honest list>
Next lever: <the biggest remaining idea, if any>
```

After the report, end the run: `rm -f .delulu/active` (keep `.delulu/CONTRACT.md` as the record).
