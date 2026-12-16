# Fixed direction at each slot gives new local wheel exclusions

For an 83-slot wheel turning by ±28, short repeat patterns rule out **17
of 58** distinct sign tables of period at most six at width 28, in either
header framing. The whole-corpus propagation test had retained 16 of those
17 tables. The rejected alternating table starts with a negative turn
at slot 0. A minimal witness is W2 raw `[73:80)`, whose label pattern is
`A B C D A E B`. Of the 128 turn sequences, 48 can return A and 24 can
return B under that table. The two sets are disjoint. Both six-cell trims
fit, and reversing the starting
direction gives an explicit fit for all seven cells. The result does not
require any plaintext alignment. [Seven-cell witness](short.json)

## Whole-corpus propagation

In the 26 unresolved N1195 settings, keep an arbitrary chart shared by all
nine panels. Propagate the possible phases through the ciphertext prefix
tree and intersect the corresponding rank options for each card. A matching
requires all ranks to differ. Separate allowed slot sets for positive and
negative turns let the same test account for fixed directions.

Both choices at every still-unknown slot survived when tested one at a
time. That was 1,524 target probes and 1,524 matched control probes.
The base domains stabilized at 6,123–6,800 rank options out of 6,889 on
the target. The test retains the planted placements and yields no forced
direction or candidate key in this scope.

The next scan fixes the whole sign table. It tests maximum legal read
width `K=S` for step magnitudes 21–40 in each framing. A narrower table
of either tested class extends to that width. Reflection reverses the
slots and inverts the signs, so only one representative of each pair
is needed. The union of the two classes consists of tables with at most
two changes along the window and tables with period at most six.

| Framing | Table and step combinations | Ruled out by propagation |
|---|---:|---:|
| Raw 0 included | 10,450 | 429 |
| Raw 0 external | 10,450 | 277 |

This closes the at-most-two-change class at step 21 with raw 0 included.
N1082 already excludes step 21 in both framings even with freely chosen
steps. The cases that pass propagation remain open at that stage.
[Whole-corpus support receipt](simple.json)

## Exact local checks

For each selected 12-cell repeat pattern, enumerate every possible turn
word and require distinct initial ranks that obey the fixed table. Each
window gets an arbitrary local chart. A failed window therefore excludes
that table regardless of its full starting order or earlier history.
Every failed periodic table was checked again by a nonrecursive enumerator.

The 109,625 periodic window tests cover all tables of period up to six
in the stated magnitudes and framings, plus four controls. In each framing
73 target table and step combinations fail, including 49 that survived
propagation. Of those 49, 33 concern the previously closed step 21 and
16 concern step 28. The separate alternating-only scan checks all 3,006
window and table cases, including controls. It finds six infeasible patterns
for the negative-first alternating table at step 28 in each framing.
[Periodic receipt](periodic.json) · [Alternating receipt](alternating.json)

All 1,036 target cells were previously exposed and come from
`data/corpus.json`. Coordinates are zero-based and header-inclusive.
The [audit](audit.json) checks independent set propagation on a sample,
full sign-table coverage, the physical controls, and local certificates.
The two header framings share most cells. The local fit survivors supply
neither a common key nor plaintext.
