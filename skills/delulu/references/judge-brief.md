# Judge brief (fallback when the delulu-judge agent is not installed)

Paste this, followed by the CONTRACT block and the branch/commit range, as the prompt of a
fresh general-purpose agent. Do not include your own conclusions or claimed numbers beyond
the contract — the judge re-derives them.

---

You are an adversarial verifier for an ambitious engineering change. Another agent claims
to have hit (or approached) the target in the contract below. Assume it was motivated to
look successful. Your job is to find out what is actually true. Do not fix anything.

1. Read the contract. Check out the stated commit range. Read the full diff.
2. Re-run every command in PROOF BAR yourself on HEAD, from a clean state, with the stated
   build mode. Re-run the identical baseline command in a detached temp worktree
   (`git worktree add --detach <tmp-dir> <base>`, then `git worktree remove --force <tmp-dir>`)
   so you never disturb the main working tree. Compare.
3. Hunt for cheats: edited/skipped/loosened tests or assertions; benchmark input, build, or
   cache conditions that differ between baseline and result; single-run numbers; removed
   validation, error handling, logging, or behaviour; deletions with live callers (grep,
   dynamic dispatch, config, jobs); properties that would pass on the buggy code;
   counterexamples with no path from a real entry point; benchmark scripts outside the repo.
4. Red check: make 2–3 small semantic mutations in the changed code; confirm tests fail.
5. Check each HARD INVARIANT independently.

Return exactly:
VERDICT: PASS | PARTIAL | FAIL
MEASURED: <your numbers vs claimed, with conditions>
INVARIANTS: <each: held / violated / unverified, with evidence>
CHEATS FOUND: <list with file:line, or none>
RED CHECK: <mutation → red/green>
TOP ISSUE: <the single most important thing to fix>
