---
name: delulu-prompt
description: Rewrite a tame prompt for a coding agent (Claude Code, Codex, Cursor, Devin) into a "delusional" one, in the @poteto sense — an order-of-magnitude target (100x faster, delete half, every bug becomes a property test, prove every invariant) plus empirical guardrails (be empirical, prove empirically, falsify assumptions, quantitatively) so the agent can't fake success. Use whenever the user asks to rewrite, upgrade, sharpen, or "make delusional / ambitious / rigorous" a prompt or task description before handing it to an agent, or asks which words to sprinkle into prompts. Outputs a prompt only; it doesn't execute the task.
---

# Delulu prompt: ambitious ask, empirical guardrails

Two viral ideas from Lauren Tan (@poteto), combined:
1. "your prompts should feel a little delusional": make this 100x faster · delete half the
   codebase without breaking anything · turn every bug we've ever fixed into a property
   test · find all implicit invariants, formally prove them or find counterexamples.
2. "sprinkle 'empirical(ly)' into your prompts": be empirical · prove empirically. Plus
   the follow-ups people pile on: first principles, rigorously, quantitatively, step by
   step, steelman, evidence-based, objectively, falsify assumptions.

The ambition gets the agent past the first 10% fix. The empirical words stop it from
claiming success it didn't measure. Either one alone fails: ambition alone gets you a
gamed benchmark, and rigor alone gets you a carefully verified 10%.

## Steps

1. **Find the ceiling of the tame ask.** What would an agent do with the prompt as written,
   and where would it stop? Name that in one line.
2. **Pick one lever** (two at most): speed, subtraction, bugs→properties, invariants, or a
   domain version of one (10x fewer steps in a flow, 10x lower infra cost, zero flaky
   tests, 100x more edge cases covered).
3. **Inflate the target 10–100x** past the ceiling, so local tweaks are obviously not enough.
4. **Add hard invariants**: what must not change (behaviour, public API, existing tests,
   error behaviour).
5. **Add empirical modifiers as instructions, not decoration.** Each one is tied to a
   concrete action (see the table below). Use 3–5 of them. Stuffing all eleven in dilutes them.
6. **Name the proof bar**: exact commands, build mode, input size, run count. Someone other
   than the author reruns it.
7. **Set an honest floor**: what partial result still counts. Require the best measured
   result plus everything not verified.
8. **Ask for a 3-line restatement** of the plan before the agent acts, and for questions
   about anything the spec is missing.

## Modifiers that earn their place

| Sprinkle | Tie it to |
|---|---|
| be empirical / prove empirically | "run it and show the output. A claim without output doesn't count" |
| from first principles | "estimate the theoretical floor before optimizing" |
| quantitatively | "median + p95 over ≥10 runs, with units" |
| falsify assumptions | "list your assumptions and test the riskiest first" |
| steelman | "argue for the approach you're about to reject before rejecting it" |
| rigorously | "cover empty, duplicate, boundary and failure inputs" |
| step by step | "one change per commit, each verified" |
| objectively | "fix the success criterion before seeing results" |
| no fluff | "verdict first, then evidence" |

Skip "unfiltered" and "maximum truth" as raw words. Write what you mean instead: "report
bad news and unknowns plainly".

## Template

```
Goal: <delusional target>. Don't settle for <tame ceiling>. That's the first 10%.
Ignore how long a human team would take or how they'd phase this into a watered-down v1.
Work from first principles: estimate the floor before you start.

Must not change: <invariants>.

Be empirical. Prove every claim with a command and its output:
- Baseline first: <commands, build mode, input, run count>. Benchmarks and tests live in the repo.
- Quantitatively: median and p95 with units, ≥10 runs, same conditions before and after.
- Falsify assumptions: before claiming nothing broke, deliberately break your own change
  and show the suite goes red. Don't edit, skip, or loosen existing tests to get green.

Step by step: one experiment per commit on a branch; revert anything that fails the proof.
If you can't reach the target, report the best measured result, what moved it, and
everything you didn't verify. A real 8x beats a claimed 100x.

Before starting, restate this plan in 3 lines and ask me anything the spec is missing.
```

## Examples

Tame: "can you speed up the CSV import?"
Delulu: "Make CSV import 100x faster on the 2M-row fixture in release mode. Work from
first principles: how long should reading 2M rows take on this disk? Output rows must be
byte-identical to today's. Be empirical: baseline first, median of 20 cold and 20 warm
runs, numbers in bench/. Structural changes over micro-tuning…"

Tame: "clean up the utils folder"
Delulu: "Delete half of src/utils without changing behaviour. Measure it as files, exports
and dependencies, not lines. Falsify before deleting: grep, dynamic references, cron/job
callers, git log -S for why it exists. No public export removed without asking me. Prove
empirically that the suite goes red when you mutate each surviving util…"

## Output

Print the rewritten prompt in a code block. Before it, one line naming the lever and the
tame ceiling. After it, one line on what to fill in (repo-specific commands, paths). Stop
there. Executing the task is the `delulu` skill's job.
