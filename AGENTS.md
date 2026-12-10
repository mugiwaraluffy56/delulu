# delulu

Skills for ambitious coding-agent work that has to be proven. Each skill is a folder in
`skills/` with a `SKILL.md`. Read the one that matches the task before starting.

- `skills/delulu/SKILL.md`: when asked for an order-of-magnitude change (100x faster,
  delete half the code, every past bug as a property test, prove the invariants). Skip it
  for small fixes.
- `skills/empirical/SKILL.md`: when asked to "be empirical", "prove it", or to decide
  which option is faster/safer/correct. Run experiments; back every claim with output.
- `skills/delulu-prompt/SKILL.md`: when asked to rewrite a prompt so it's ambitious but
  verifiable. Output the prompt only.
- `skills/delulu-ablate/SKILL.md`: when asked whether agent docs/rules/skills actually
  help, or to prune them. Convert rules into checks; keep text only if an ablation shows
  it earns its tokens.

Always: never weaken, skip or edit existing tests to get green. Measure before claiming,
and report what you didn't verify.
