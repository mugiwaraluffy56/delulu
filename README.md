<p align="center"><img src=".claude-plugin/icon.png" width="128" alt="delulu icon"></p>

# delulu: delusional prompting, with receipts

A Claude Code plugin (Codex works too) built on two viral posts by Lauren Tan (@poteto).

**"your prompts should feel a little delusional"**
- make this 100x faster
- delete half the codebase without breaking anything
- turn every bug we've ever fixed into a property test
- find all implicit invariants, formally prove them or find counterexamples

**"it's kind of a cheat code to sprinkle 'empirical(ly)' into your prompts"**
- be empirical
- prove empirically

Plus the follow-up list people pile on: first principles, rigorously, quantitatively, step by
step, no fluff, steelman, evidence-based, objectively, maximum truth, falsify assumptions.

An ambitious target pushes an agent past the first 10% fix. Empirical words stop it from
claiming wins it never measured. On their own, both fail. Ambition alone gets you a gamed
benchmark: warm caches, dev-build baselines, loosened tests, deleting code a cron job still
calls. Rigor alone gets you a carefully verified 10%. This plugin turns both into behaviour
you can check.

## Skills

| Skill | Use it for | Example |
|---|---|---|
| `delulu` | Running an ambitious engineering change end to end: contract, baseline, one experiment per commit, anti-cheat checks, independent judge, report | `be delusional: make the import pipeline 100x faster` |
| `empirical` | Answering or deciding with evidence: run it, falsify assumptions, quantify, steelman, end with a claims ledger | `is set() really faster than a list for 50 items? be empirical` |
| `delulu-prompt` | Rewriting a tame prompt into an ambitious one with empirical guardrails, without running it | `rewrite this prompt to be delusional: "clean up utils/"` |

Agent: **`delulu-judge`** is an adversarial verifier. It reruns the proof bar itself, hunts
for benchmark gaming and weakened tests, mutation-checks the suite, and returns
PASS / PARTIAL / FAIL.

Every `delulu` run ends with a DELULU REPORT: target vs measured result, invariants, red
check, judge verdict, and what wasn't verified. Small tasks are skipped on purpose.

## Install

Claude Code, from the marketplace in this repo:

```
/plugin marketplace add mugiwaraluffy56/delulu
/plugin install delulu@delulu
```

Without the plugin system (symlinks into `~/.claude`, or `./.claude` with `--project`):

```bash
git clone https://github.com/mugiwaraluffy56/delulu && cd delulu && ./install.sh
```

## Layout

```
.claude-plugin/                 plugin.json, marketplace.json, icon.png
.codex-plugin/plugin.json       Codex manifest
skills/
  delulu/
    SKILL.md                    triage → contract → loop → anti-cheat → judge → report
    references/levers/          speed · subtract · bugs-to-properties · invariants
    references/judge-brief.md   verifier prompt for when the judge agent isn't installed
    scripts/bench.py            runs a command N times, median/p95, compares to baseline
    scripts/redcheck.py         mutates code, checks the suite goes red, restores it
    scripts/bug_mine.py         lists fix commits from git history
  empirical/SKILL.md            rigor words → concrete behaviours + claims ledger
  delulu-prompt/SKILL.md        tame prompt → delusional prompt with empirical guardrails
agents/delulu-judge.md          adversarial verifier
evals/                          claude plugin eval cases + trigger eval set
tests/run.sh                    script self-tests (run in CI)
install.sh                      non-plugin install
```

## Development

```bash
tests/run.sh                                                    # script self-tests
claude plugin validate .                                        # manifests, skills, agent
claude plugin eval . --allow-tools Write,Edit,Bash --scaffold   # real, billed model runs
```

Development benchmark, with the skill vs without it (one run per case):

| Case | With skill | Without skill |
|---|---|---|
| rewrite-tame-prompt | 7/7 | 3/7 |
| speed-report-100x | 8/8 | 3/8 |

On the speed case, both runs reached about 830x. The difference was proof. Only the skill
run recorded a baseline, closed test gaps, mutation-checked the suite, and had a judge,
which caught a real error-handling regression. The `empirical` and `delulu-prompt` skills
came after that benchmark; their eval cases are included but haven't been scored yet.

## Sources

- poteto, "your prompts should feel a little delusional": https://x.com/poteto/status/2126754224843473374
- poteto, "sprinkle 'empirical(ly)' into your prompts" (Dec 2026 post on X)
- MindStudio, "Delusional Prompting: Why Absurd AI Agent Goals Beat Modest Ones": https://www.mindstudio.ai/blog/delusional-prompting-ai-agents
- gengu312/poteto-delusional (triage and anti-pattern ideas): https://github.com/gengu312/poteto-delusional
- Dan McAteer, /be-delusional: https://x.com/daniel_mac8/status/2126853908005876195

## License

MIT
