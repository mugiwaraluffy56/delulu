# Ablation protocol

The goal is a fair fight between text sets. Everything except the text under test is held fixed.

## Build the conditions from commits

```bash
git switch -c ablate/A               # full current text (after the prune-and-enforce pass)
git switch -c ablate/B ablate/A      # remove non-domain text (style guides, generic skills), commit
git switch -c ablate/C ablate/A      # remove all skills and extra docs, keep a minimal root file, commit
git diff ablate/A ablate/C --stat    # must touch ONLY agent-facing text files
```

If the diff touches anything else (code, tests, configs), the comparison is contaminated.

## Tasks and rubric

- Use real tasks from this repo's history: a recent issue, or a past commit reverted to its parent.
- Write the rubric before running: 0–10 points split across correctness (probe tests),
  follows repo conventions (lint/type/test pass), scope (no unrelated changes), and quality
  notes the judge scores blind.
- **Probe tests** live outside the repo (e.g. `~/ablate-probes/<task>/`) and are copied in
  only at grading time, so no condition can see them.

## Pre-registration

`.delulu/ablate/preregistration.md` committed before the first run, containing: tasks,
rubric, conditions, replicate count, model, and the prune rule. Example rule: "for each
pair (A vs B, B vs C), drop the larger text set unless its median beats the smaller one by
≥ 2 points on every task." Ties go to the smaller set, because fewer tokens is the default.

## Running replicates

For each condition × task × replicate (3 each):

```bash
git worktree add ../ablate-A-t1-r1 ablate/A
cd ../ablate-A-t1-r1
claude -p "$(cat ~/ablate-probes/t1/prompt.md)" \
  --output-format stream-json --verbose --model <same model every run> \
  > ~/ablate-runs/A-t1-r1.jsonl
git add -A && git commit -qm run
```

Fresh session per run, same prompt file, same model, no shared caches or memory. (On
non-Claude harnesses like Codex, Gemini, Cursor, or Devin, substitute that harness's
non-interactive CLI flag for `claude -p` while keeping the same isolation.) Record
tokens and duration from the transcript's final result event.

## Leak audit

`python3 <skill-dir>/scripts/ablate.py leaks ~/ablate-runs/A-t1-r1.jsonl --repo ../ablate-A-t1-r1`
shows which instruction files were actually opened. Text that's present but never opened
only helps if it was already injected into context (root CLAUDE.md/AGENTS.md); note which.

## Blind grading

```bash
python3 <skill-dir>/scripts/ablate.py blind \
  --run A-t1-r1=../ablate-A-t1-r1:ablate/A --run C-t1-r1=../ablate-C-t1-r1:ablate/C ... \
  --out ~/ablate-blind/t1 --seed 7
```

Copy the probe tests into each run's worktree and run them; record pass counts against the
random ids, not the labels. Give the judge (a different model from the one that ran the
tasks) only `~/ablate-blind/t1/` plus the rubric. Unblind with the `.key.json` only after
all scores are in.

## Decide

Apply the pre-registered rule mechanically. Report medians *and* individual scores; with
n=3, one outlier moves a median, so say when a decision hangs on a single run. Delete what
the rule says to delete, even if it feels useful. That's the whole point.
