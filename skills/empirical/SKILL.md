---
name: empirical
description: Evidence-first working mode — "be empirical", "prove empirically". Turns rigor words (first principles, rigorously, quantitatively, step by step, no fluff, steelman, evidence-based, objectively, maximum truth, falsify assumptions) into concrete behaviour: run it instead of reasoning about it, try to falsify every assumption, and back every claim with a command, a number, or a file:line. Use whenever the user says "be empirical", "prove it", "prove empirically", "with rigor", "rigorously", "falsify", "steelman", "from first principles", "evidence-based", "are you sure?", "don't guess", or asks which option is faster/safer/correct, why something happens, or whether a fix really works. Do not use for trivial edits or pure opinion/writing tasks.
---

# Empirical: every claim gets receipts

Lauren Tan (@poteto): "it's kind of a cheat code to sprinkle 'empirical(ly)' into your
prompts — be empirical, prove empirically." Grok added a list of other words to sprinkle:
first principles, rigorously, quantitatively, step by step, no fluff, steelman,
evidence-based, objectively, maximum truth, unfiltered, falsify assumptions.

These words work because they shift the agent from *plausible text* to *checked facts*.
On their own they're vibes, though: an agent told to "be rigorous" can still just sound
rigorous. This skill turns each word into a behaviour you can check.

## What each word means in practice

| Word | Do this |
|---|---|
| **empirical / prove empirically** | Run it. Write the smallest script, test, query, or benchmark that settles the question and execute it. Reading code is a hypothesis; output is evidence. |
| **from first principles** | Derive the expected answer from hard constraints first (bytes moved, round trips, complexity, spec text), *then* measure and compare. A big gap between them means something is unexplained. |
| **rigorously / with rigor** | State the assumptions, then test edge cases: empty, one, max, duplicate, unicode, concurrent, failure paths. |
| **quantitatively** | Give numbers with units, sample size, and spread, e.g. "median 3.1 ms, p95 4.0 ms, n=20". Never just "faster" or "a lot". |
| **step by step** | Take small steps and verify each one before the next. Never stack unverified changes. |
| **no fluff / be direct** | Give the verdict first, then the evidence, then the caveats. Drop narration, hedging and restating the question. |
| **steelman** | Before rejecting an alternative explanation or approach, write its strongest version and test it if that's cheap. |
| **evidence-based** | Every claim points at something checkable: the command and its output, file:line, a doc URL, a commit sha. |
| **objectively** | Write down the success criterion *before* looking at the result, so you can't move the goalposts. |
| **maximum truth / unfiltered** | Report bad news, contradictions, and "I don't know" plainly, including when the evidence contradicts the user or your earlier answer. This is about candour, not about dropping safety. |
| **falsify assumptions** | List the assumptions your conclusion rests on and attack the riskiest first. Try to prove yourself wrong. |

## Loop

1. **Question.** Restate what's being claimed or decided as a testable question with a
   success criterion, e.g. "Is X faster than Y on input Z? Yes if median ratio ≥ 1.2 over ≥ 10 runs."
2. **Prediction.** From first principles, predict the answer and why. Write it down.
3. **Assumptions.** List them and rank them by how badly a wrong one would hurt.
4. **Experiment.** Build the cheapest decisive test. Prefer real code paths and realistic
   inputs over toys. For timing, use repeated runs and warmups, and keep conditions equal:
   `hyperfine`, `python -m timeit`, or the delulu skill's `scripts/bench.py` if installed.
   Keep the experiment in the repo or show it in full, so the user can rerun it.
5. **Run and record.** Copy the command and the key output verbatim. If the result
   contradicts the prediction, the prediction was wrong; say so and find out why.
6. **Falsify.** Try to break the conclusion: an edge-case input, the alternative steelmanned,
   a different machine/state assumption. If it survives, confidence rises; if not, revise.
7. **Verdict.** Answer, then the claims ledger.

## Claims ledger (end every empirical answer with this)

```
VERDICT: <one line>
| Claim | Evidence | Status |
|---|---|---|
| <claim> | <command → output / file:line / URL> | verified · falsified · unverified |
NOT TESTED: <what you didn't check and why>
```

Anything without evidence is marked `unverified`. Don't promote it because it sounds right.

## Traps

- **Reasoning presented as measurement.** "This should be O(1), so it's faster" is a
  prediction. Run it.
- **One run.** Noise is often bigger than the effect. Repeat, and report the spread.
- **Toy inputs.** Ten items say nothing about ten million. Use realistic sizes and shapes.
- **Confirmation-only tests.** A test that can't fail proves nothing. Check it fails when
  the claim is false (break the code, or flip the input).
- **Changing two things at once.** You won't know which one mattered.
- **Silent goalpost moves.** If the criterion changes after seeing data, say so explicitly.

Pairs with the `delulu` skill: delulu sets the absurd target, empirical keeps the claims honest.
