# contributing

prs welcome. keep them small and focused.

## setup

```
git clone https://github.com/mugiwaraluffy56/delulu && cd delulu
tests/run.sh
claude plugin validate .
```

both have to pass before you open a pr. ci runs the same thing.

## layout

- `skills/<name>/SKILL.md` is the skill. frontmatter needs `name` and `description`. the description decides when it triggers, so be specific about when to use it and when not to
- `skills/<name>/references/` is stuff the skill reads only when it needs it. keep `SKILL.md` lean and push detail here
- `skills/<name>/scripts/` is stdlib python only. every script needs a `--self-test` and a line in `tests/run.sh`
- `agents/`, `commands/`, `hooks/` are the judge agent, the `/judge` command, and the test guard hook
- the manifests (`.claude-plugin`, `.codex-plugin`, `.github/plugin`, etc) all share the same version. bump them together

## adding a lever

the four playbooks live in `skills/delulu/references/levers/`. a new one needs:

1. the delusional ask, in one line
2. how to take an honest baseline
3. moves ranked by how much they usually help
4. the specific ways this lever gets cheated, and how to catch them

then add it to the `LEVER:` line in `skills/delulu/SKILL.md`.

## changing a skill

if you change how a skill behaves, run the eval for it (`claude plugin eval .`, these are real billed runs) and put before/after numbers in the pr. if you find a new way agents cheat, add a check (test, hook, script), not just more text.

## commits

one line, imperative ("add x", "fix y"), under 72 chars, signed off with `git commit -s`.
