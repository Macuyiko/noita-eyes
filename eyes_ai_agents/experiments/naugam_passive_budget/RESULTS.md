# A shared passive-swap budget gives a weak bound and no recovered key

N845: no key, plaintext, or mechanism exclusion. This is new inexpensive
inference for fixed Naugam83/D33/rightS8/K41 with a common arbitrary initial
deck, rather than a repeat of N805's linked-circle SMT encoding or another
Painless run. No repeated-plaintext word hypotheses are used.

Each emission swaps the observed card with one other card. Exactly one card
therefore receives a passive -D move on every distinct ciphertext-prefix edge.
For each card/initial slot, a weighted one-card tree projection computes the
minimum possible number of such passive moves. Sibling branches share their
entry position and use distinct heads: at most one can passively touch the
tracked card. With K41 and at most9 siblings, untouched branches have enough
distinct alternative heads. Thus this projected minimum is exact for the
one-card relaxation, while different cards can still disagree about swaps.

A minimum-cost assignment of83 cards to83 initial slots combines those
costs. Its objective is a valid lower bound on total passive moves. Exceeding
the number of tree edges would refute the fixed model; that does not happen.

| Dataset | Unique prefix edges | Minimum assigned cost | Slack | Estimate illegal reads |
|---|---:|---:|---:|---:|
| Exposed source673000 | 918 | 153 | 765 | 332 |
| Exposed source827000 | 1036 | 201 | 835 | 373 |
| Eyes, first symbol external | 918 | 214 | 704 | 374 |

The full1036-cell corpus was loaded; the target explicitly uses all1027
external-first payload cells. Source0 retains1027 cells; source1 retains its
already-frozen1036 included-first cells. Identical prefixes are counted once,
not as separate physical moves. The target/source0 topology is shared and
these are not independent null replications.

## Does the assignment provide a useful starting deck?

Not enough for the demonstrated repair method. The two estimated decks are
71 and65 arbitrary transpositions from the true keys (Cayley distance).
Uniform-key128-draw baselines have median79 and78.5, with ranges71..82 and
73..82. Estimated illegal-prefix counts332/373 improve on random medians
465.5/525.5, but neither estimate enters the already demonstrated<=16-swap
repair regime. No local descent, full solver, parameter tuning, or actual
key fitting follows. Comparing exposed source keys is not blind prediction.

The objective also should not be mistaken for a likelihood: true root
assignments have projected costs208 and276, strictly above the minima153
and201. Thus both true keys are provably NOT optimizers of this relaxed
minimum-passive-cost objective. The assignment is a bound/heuristic estimate,
not a recovered or even physically compatible cipher key.

## Verification and scope

Independent audit PASS, about5.21 seconds:

- All83 card-cost rows independently recomputed for every dataset by explicit
  enumeration of which child, if any, passively touches the card.
- Every assignment certified optimal by feasible dual potentials, equality
  on assigned edges, and equal primal/dual objectives; all6889 inequalities
  checked per dataset, without relying on a second assignment solver.
- Literal distinct-head enumeration on120 tiny trees agrees for all4440
  tracked-card initial states. A universally forbidden adjacent-double
  seven-card example rejects by the bound.
- Stationary-board replay with an accumulated rotation clock independently
  checks all estimated/source keys and all256 uniform baseline candidates.
  At the true keys, per-card projected minima do not exceed actual passive
  counts, which sum to exactly one per prefix edge.

The producer takes about0.72..0.84 seconds per cost-table/matching/estimate
case, excluding subsequent random baseline evaluation. No search cap fires.
No p-value, family exclusion, unseen plaintext prediction, or claim that
the costs estimate the number of compatible keys is made.

This scalar budget leaves substantial slack. Its measured initializer does
not justify another expensive recovery attempt. More time on this same bound
cannot improve its exact optimum; stronger coupling between cards would be
needed. Existing pair-projection results remain unchanged.

Coordinates raw zero-based/header-inclusive/half-open; target payload time
is raw-1. All sources and target structure were previously exposed. Hashes,
full cost tables, matching duals, exact estimate keys and diagnostics are in
result.json/audit.json. Sole actual corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

```text
uv.exe run --no-project python -B experiments/naugam_passive_budget/run.py
uv.exe run --no-project python -B experiments/naugam_passive_budget/check.py
```
