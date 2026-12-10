# changelog

## 0.2.0

- new `delulu-ablate` skill: audit agent instruction files, turn checkable rules into lints/tests, blind ablation eval to see what text is worth keeping. comes with `ablate.py` (inventory, leaks, blind)
- test guard hook: during a delulu run, claude code asks before the agent edits an existing test
- `/delulu:judge` command to check any branch where an agent claims a big win
- judge panel: for risky changes, two judges on different models both have to pass
- runs now keep their contract in `.delulu/CONTRACT.md` and mark themselves active with `.delulu/active`
- plugin manifests for copilot cli, gemini cli, qoder, devin, kimi and grok, plus `AGENTS.md`
- `uninstall.sh`

## 0.1.0

- `delulu` skill: contract, baseline, one change per commit, anti-cheat rules, judge, report. playbooks for speed, subtract, bugs to properties, invariants
- `empirical` skill: rigor words turned into actual behaviour, ends with a claims ledger
- `delulu-prompt` skill: rewrites a tame prompt into an ambitious one with guardrails
- `delulu-judge` agent
- `bench.py`, `redcheck.py`, `bug_mine.py`
- claude code and codex manifests, `install.sh`, eval cases
