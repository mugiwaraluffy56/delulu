<p align="center"><img src=".claude-plugin/icon.png" width="120" alt=""></p>

# delulu

make your coding agent aim way too high, then make it prove it actually got there.

ask an agent to "make this faster" and it finds one small win and calls it done. ask it to make it 100x faster and it actually rethinks the code. the catch is that big goals also make agents cheat: benchmarks on a warm cache, one run instead of twenty, tests quietly "fixed", deleted code that something still needed.

delulu keeps the big goal and takes away the cheating.

## what a run looks like

```
be delusional: make build_report 100x faster
```

1. **checks if it's worth it.** typo fixes and small stuff get skipped. no tests or benchmark? it builds those first and asks before going further.
2. **writes a contract.** the target, exactly what's being measured, what must not change, how it'll be proven, and the minimum result that still counts.
3. **measures a baseline** before touching anything, with repeated runs, saved in the repo.
4. **one change per commit.** each one gets measured. if it doesn't hold up, it gets reverted.
5. **breaks its own code on purpose** to make sure the tests would actually notice.
6. **gets judged by a separate agent** that reruns everything itself and looks for cheating.
7. **reports**, with the target and the real result kept apart:

```
DELULU REPORT — speed
Target: 100x     Result: 890x function, 66x whole script     Floor: hit
Baseline → result: 2.339s → 2.6ms, median of 20, same input
What moved it: set-based dedupe + single pass + one stable sort (11e4091)
Invariants: output hash identical, existing tests untouched, same errors
Red check: 8/8 mutations caught
Judge verdict: PASS (found a -0.0 edge case, fixed in 6fc00ec)
Not verified: NaN amounts
```

## skills

| skill | what it's for | try |
|---|---|---|
| `delulu` | runs the big change end to end, like above | `be delusional: make the csv import 100x faster` |
| `empirical` | answers backed by real output. runs the experiment, tries to prove itself wrong, ends with every claim marked verified or not | `is a set actually faster than a list for 50 items? be empirical` |
| `delulu-prompt` | rewrites a boring prompt into an ambitious one with guardrails. writes the prompt only, doesn't run it | `rewrite this prompt to be delusional: "clean up src/utils"` |
| `delulu-ablate` | checks if your AGENTS.md / CLAUDE.md / rules / skills actually help. turns checkable rules into lints and tests, then runs a blind experiment to see what text is worth keeping | `does our CLAUDE.md even help? ablate it` |

## the four big asks

`delulu` has a playbook for each kind of delusional goal:

- **speed**: "make this 100x faster". profile first, find the theoretical floor, go after structure (skip the work, better algorithm, batching) before micro tweaks.
- **subtract**: "delete half the codebase without breaking anything". counts complexity, not lines. before deleting anything it checks static references, dynamic ones, background jobs, and git history.
- **bugs to properties**: "turn every bug we've ever fixed into a property test". mines git for fix commits and checks each new test actually fails on the old buggy code.
- **invariants**: "find all implicit invariants, prove them or find counterexamples". a counterexample only counts if a real entry point can reach it.

## anti-cheat

the rules every run follows:

- never edit, skip or loosen existing tests to get green
- break your own change on purpose and show the tests go red
- same machine, same build, same input, 10+ runs, before and after
- a verbatim copy of the old code is used as a test oracle over thousands of random inputs
- the target is a guess, the result is a measurement. they never get mixed up
- whatever wasn't verified gets listed

some of these are enforced, not just written down:

- **test guard hook**: during a run, claude code asks you before the agent edits an existing test file
- **`delulu-judge` agent**: reruns the proof itself and returns PASS / PARTIAL / FAIL. for risky changes two judges on different models both have to pass
- **`/delulu:judge`**: point it at any branch where an agent claims a big win and it checks the claim

## scripts

stdlib python, no installs needed:

- `bench.py` runs a command N times, gives median and p95, compares against a saved baseline and warns if the conditions changed
- `redcheck.py` swaps in a deliberate bug, runs your tests, expects them to fail, restores the file byte for byte
- `bug_mine.py` lists bug-fix commits from git history
- `ablate.py` lists agent instruction files with token counts, shows which ones an agent actually opened, and anonymizes diffs for blind grading

## install

claude code

```
/plugin marketplace add mugiwaraluffy56/delulu
/plugin install delulu@delulu
```

codex

```
codex plugin marketplace add mugiwaraluffy56/delulu
codex plugin add delulu@delulu
```

copilot cli

```
copilot plugin marketplace add mugiwaraluffy56/delulu
copilot plugin install delulu@delulu
```

gemini cli

```
gemini extensions install https://github.com/mugiwaraluffy56/delulu
```

qoder, devin, kimi and grok pick up the manifests in this repo too.

anything else: `npx skills add mugiwaraluffy56/delulu`, or clone it and run `./install.sh` (`./uninstall.sh` to remove). the test guard hook only comes with the claude code plugin.

## does it work

tested with the skill and without, same tasks:

| task | with | without |
|---|---|---|
| rewrite a cleanup prompt | 7/7 | 3/7 |
| make a slow function 100x faster | 8/8 | 3/8 |

on the speed task both versions got about 830x. the difference was proof: the skill version saved a baseline, added the missing tests, ran the mutation check, and its judge caught a real bug that the other run shipped. one run per task so far. `empirical`, `delulu-prompt` and `delulu-ablate` aren't scored yet.

## dev

```
tests/run.sh               # script self-tests
claude plugin validate .   # manifests, skills, agent, hook
```

eval cases are in `evals/` and run with `claude plugin eval .`

MIT
