---
description: Adversarially verify an agent's claimed win (speedup, safe deletion, proven invariant) on the current branch
argument-hint: "[claim to verify, e.g. 'parser is 40x faster'] [base branch, default main]"
---

Verify this claim without trusting whoever made it: $ARGUMENTS

1. Work out the base: use the base branch named in the arguments, otherwise `main` (or
   `master`). Diff is `git diff <base>...HEAD`. If `.delulu/CONTRACT.md` exists, use it as the
   contract; otherwise write a minimal one from the claim (target, hard invariants = existing
   tests + outputs + public API + error behaviour, proof bar = the commands that would settle it).
2. Spawn the `delulu:delulu-judge` agent (or `delulu-judge` if installed standalone; if
   neither exists, a general-purpose agent briefed with the delulu skill's
   `references/judge-brief.md`). Pass the contract and base..HEAD range only, not the
   claim's supporting numbers.
3. Relay its verdict block unchanged, then add one line: what to fix first.

Don't modify code yourself. The judge's mutation check restores files; confirm `git status`
is unchanged at the end.
