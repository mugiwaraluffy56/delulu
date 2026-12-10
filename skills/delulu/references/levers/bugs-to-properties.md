# Lever: bugs→properties — "turn every bug we've ever fixed into a property test"

Goal: each historical fix becomes a *general* property that would have caught the bug and
its whole family — not a single regression example.

## Mine the history
- `python3 scripts/bug_mine.py --since 3.years --out bench/bugs.json` lists fix-like commits
  (subject matches fix/bug/regress/crash/hotfix/patch/issue refs) with changed files.
- Also check the issue tracker / CHANGELOG if the user points you there.
- Triage each into: (a) logic bug with a testable rule, (b) environment/config bug (skip,
  note), (c) already covered by a property (skip, cite the test).

## For each bug in (a)
1. Read the fix diff (`git show <sha>`). State the bug in one line: input class → wrong output.
2. Generalise: what rule did the code break? Common shapes:
   - round-trip: `decode(encode(x)) == x`
   - idempotence: `f(f(x)) == f(x)`
   - invariant preservation: balance ≥ 0, sorted stays sorted, len(out) ≤ len(in)
   - oracle/model: fast impl == slow obvious impl
   - metamorphic: `f(x + padding)` relates predictably to `f(x)`
   - boundaries: empty, one, max, unicode, negative, timezone/DST, concurrent
3. Write it with the project's property framework (Hypothesis, fast-check, proptest,
   jqwik, QuickCheck, `testing/quick`/rapid). Add one if none exists only with user approval;
   otherwise write a seeded randomized loop with the stdlib.
4. **Prove it bites**: check out the parent of the fix commit's code for that function (or
   revert the fix locally with `scripts/redcheck.py` using the fix diff as the mutation) and
   confirm the property fails. A property that passes on the buggy code is decoration.
5. Restore, confirm it passes on HEAD, commit as `test: property for <sha> <one-line bug>`.

## Report
Table: sha · bug · property · bites-on-buggy-code (yes/no) · status. Count of bugs mined,
covered, skipped (with reason). Any new failures on HEAD are real findings — surface them,
don't fix silently.
