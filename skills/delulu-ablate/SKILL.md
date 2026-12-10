---
name: delulu-ablate
description: Audit the agent-facing text in a repo (AGENTS.md, CLAUDE.md, skills, Cursor/Windsurf rules, spec and architecture markdown), convert every mechanically enforceable rule into code (lints, types, tests, CI, hooks), delete prose that restates the code, then run a blinded ablation eval to prove empirically which remaining text earns its context window. Use whenever the user asks whether their CLAUDE.md/AGENTS.md/skills/rules actually help, wants to prune or shrink agent instructions, says "too much context", "are my rules even read", "ablate", "replace docs with lints/tests", or wants evidence before adding more agent docs.
---

# Delulu ablate: text has to earn its tokens

Agent instructions pile up. Most of them either restate code the agent can read, or state a
rule a linter could enforce for free. The rest might help, or might quietly hurt. The
delusional target here: **replace as much agent-facing prose as possible with executable
checks, then keep only the text that a blinded experiment shows actually helps.**

## 1. Inventory

List every agent-facing text file with its byte size: `AGENTS.md`, `CLAUDE.md` (all
levels), `.claude/skills/**`, `.cursor/rules/**`, `.windsurf/rules/**`, `.clinerules*`,
`.github/copilot-instructions.md`, `.kiro/steering/**`, and architecture/spec docs that
agents are pointed at. Run `<skill-dir>/scripts/ablate.py inventory --repo .` (resolve
`<skill-dir>` from this skill's directory, since `cwd` is the target repo) for the table.

Then split each file into claims and classify every claim:

| Class | Example | Action |
|---|---|---|
| **Restates code/types** | "UserService lives in src/users" | delete |
| **Mechanically enforceable** | "never import from internal/", "use pnpm", "all handlers return Result" | convert into a lint rule, type, test, CI step, or hook, then delete the prose |
| **Irreducible judgment** | "prefer boring tech for infra", "ask before schema changes" | keep only if concise; candidate for ablation |

Write the classification to `.delulu/ablate/claims.md` (claim · file:line · class · action).

## 2. Prune and enforce (before any eval)

- Enforceable first: write the check, prove it fires (break the rule once, see it fail), wire
  it into CI or a pre-commit/agent hook, *then* delete the sentence. A rule without a check
  stays prose until the check exists.
- Delete restated facts.
- Shrink root instructions to what automated checks cannot catch.
- Commit each conversion separately so the ablation conditions can be built from commits.

## 3. Blinded ablation eval

Read `references/ablation-protocol.md` before starting. Summary:

1. **Tasks.** Pick 1–2 representative real tasks from this repo with an objective rubric
   and stress tests (hidden probe tests the agent never sees).
2. **Pre-register the prune rule** in `.delulu/ablate/preregistration.md` *before any run*,
   e.g. "drop the larger text set unless its median score beats the smaller one by ≥ 2 points".
   Commit it. Changing it after seeing results invalidates the eval.
3. **Conditions**, on clean commits that differ ONLY in the text under test:
   - A: full current instructions and skills
   - B: domain-only instructions
   - C: minimal root instructions only (no skills, no extra docs)
4. **Replicates**: 3 fresh, isolated runs per condition per task (separate worktrees, fresh
   sessions, same model, same prompt).
5. **Leak audit**: from each transcript, list which instruction files were actually opened
   vs only present in the system prompt. A skill that was never opened can't have helped.
6. **Blind grading**: strip branch names, SHAs, condition labels and agent notes. Grade
   diffs + built artifacts only, with a separate judge model plus the automated probe tests.

## 4. Report and act

```
ABLATION SCORECARD
Task | A median (scores) | B median | C median | probe tests A/B/C
Prune rule: <as pre-registered>  →  decision per text set
Never opened: <files>
Helped: <where extra text changed outcomes, with transcript evidence>
Hurt: <where it distracted, caused over-engineering, or contradicted the code>
Deleted: <files/sections removed under the rule>
New checks: <lints/tests/hooks added, each proven to fire>
```

Delete everything that fails the pre-registered rule. Turn each recurring failure mode
you saw into a test or lint, **not new prose**.

## Cost

3 conditions × 3 replicates × 1–2 tasks = 9–18 agent runs plus judging. Say the estimate
to the user and get a go-ahead before step 3. Steps 1–2 are cheap and often worth doing alone.
