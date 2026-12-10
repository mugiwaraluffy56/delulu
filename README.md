<p align="center"><img src=".claude-plugin/icon.png" width="120" alt=""></p>

# delulu

skills that make your coding agent aim way too high, and then make it prove it actually got there.

## why

lauren ([@poteto](https://x.com/poteto/status/2126754224843473374)) posted that your prompts should feel a little delusional. stuff like:

- make this 100x faster
- delete half the codebase without breaking anything
- turn every bug we've ever fixed into a property test
- find all implicit invariants, formally prove them or find counterexamples

then a follow up: sprinkle "be empirical" and "prove empirically" into your prompts.

i tried it and it works. ask for 100x and the agent stops doing the lazy 10% fix and actually rethinks the thing. the problem is it also starts lying to you. warm cache benchmarks, one run instead of twenty, "fixed" tests, deleted code that a cron job still needed. so i made these skills to keep the big goals and kill the cheating.

## what's in here

**skills**

- `delulu` does the actual run. it writes a contract first (target, what can't change, how it'll be proven), measures a baseline, makes one change per commit, breaks its own code on purpose to check the tests notice, then gets a separate agent to check its work.
- `empirical` is for when you want answers backed by real output, not vibes. it runs the experiment, tries to prove itself wrong, and ends with a list of every claim and whether it was verified.
- `delulu-prompt` takes your boring prompt and rewrites it into a delusional one with guardrails. it only writes the prompt, doesn't run anything.
- `delulu-ablate` checks if your AGENTS.md / CLAUDE.md / rules / skills actually help. turns the rules that can be checked into lints and tests, deletes the rest, and runs a blind experiment to see what text is worth keeping.

**other stuff**

- `delulu-judge` agent. reruns the benchmarks itself and looks for cheating. says PASS, PARTIAL or FAIL.
- `/delulu:judge` command. point it at any branch where an agent claims some big win and it checks it.
- a hook that asks you before the agent edits an existing test during a delulu run. that's the most common way these runs cheat.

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

anything else: `npx skills add mugiwaraluffy56/delulu`, or clone it and run `./install.sh`. the hook only comes with the claude code plugin install.

## how i use it

```
be delusional: make the csv import 100x faster
is a set actually faster than a list for 50 items? be empirical
rewrite this prompt to be delusional: "clean up src/utils"
does our CLAUDE.md even help? ablate it
/delulu:judge it says the parser is 40x faster now
```

small stuff like fixing a typo won't trigger it.

## does it actually work

i tested it on two tasks, with the skill and without:

| task | with | without |
|---|---|---|
| rewrite a cleanup prompt | 7/7 | 3/7 |
| make a slow function 100x faster | 8/8 | 3/8 |

on the speed one both got about 830x. the difference was the skill version actually proved it: baseline saved, missing tests added, mutation check, and the judge caught a real bug the other run shipped. only one run per task so far, so take it with some salt. `empirical`, `delulu-prompt` and `delulu-ablate` don't have scores yet.

## dev

```
tests/run.sh
claude plugin validate .
```

## credits

[@poteto](https://x.com/poteto) for the original idea, [mindstudio's writeup](https://www.mindstudio.ai/blog/delusional-prompting-ai-agents) for the failure modes, [gengu312/poteto-delusional](https://github.com/gengu312/poteto-delusional) and [@daniel_mac8](https://x.com/daniel_mac8/status/2126853908005876195) for earlier takes on it.

MIT
