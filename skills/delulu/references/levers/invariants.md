# Lever: invariants — "find all implicit invariants, formally prove them or find counterexamples"

Goal: surface the rules the code silently depends on, then either establish them or break
them with a reachable counterexample.

## Harvest candidates
Look for assumptions that are believed but not enforced:
- comments ("never null here", "always sorted", "must be called after init")
- assertions, early returns, defensive checks in one caller but not another
- types weaker than usage (string IDs used as ints, optional treated as present)
- ordering/lifecycle (open before read, lock before write, migrate before serve)
- numeric (non-negative balances, no overflow, sums match, unique keys)
- cross-system (cache consistent with DB, schema matches serializer, enum matches DB values)
Write each as a precise statement: *for all <inputs/states reachable via X>, <predicate>*.

## Rank
By blast radius if violated × plausibility of violation. Work top-down; aim for breadth on
harvesting, depth on the top 5–10.

## Establish or break each one
Pick the strongest tool the project can afford, in this order of cost:
1. **Types** — make the invalid state unrepresentable (newtypes, non-null, enums). Best proof.
2. **Property test / fuzz** — generate inputs through the public entry point and assert the
   predicate. Run long enough to matter (≥10k cases or a time budget).
3. **Model checking / formal** — only when the user wants it and the tooling exists
   (TLA+, Alloy, Dafny, Kani, CBMC, Lean, z3). Prove the abstract model *and* say how the
   model maps to code; an unconnected proof is not a proof of the code.
4. **Runtime assertion** at the boundary, with user approval, as a last resort.

## Counterexamples
A counterexample counts only with a reproducible trace from a real entry point (API call,
CLI invocation, job input) to the violation. Minimise it. Record: invariant, input, path,
observed vs expected, severity. Unreachable violations go in a separate "latent" list.

## Report
Table: invariant · status (proved by types / property-tested N cases / counterexample /
latent / unverified) · evidence. Fixes for counterexamples are separate commits after the
user sees the list.
