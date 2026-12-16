# Constructing the trigger-30 wheels

Freeze the full N577 plus repeat-only Caboose ties and the
trigger-30 shared raw-1 bit. Use independent input steps
in two 83-eye wheel orderings, with toggle at coordinate
zero on both wheels. Enumerate the linear nullspace and
search for two permutations by updating one free variable
at a time. All proposals preserve the tied linear equations.
First minimize duplicate coordinates. After finding a valid
key, use only the first two thirds of each panel to minimize
total distinct steps across the two banks. Freeze the key
before measuring suffix step coverage. The tied constraints
were taken from exposed full panels, so this is retrospective
and the suffix is partially exposed through the ties.

Use six seeds and up to 80000 proposals per phase per seed,
on the target and a known eight-input plant generated using
the same equality partition and panel lengths. Fixed-key
plant replay checks mechanics separately from blind recovery.
A collision-only score serves as an optimizer ablation.
For every valid key, check permutation, all tied steps,
and whether cross-bit ties agree with a one-to-one pairing
of steps. Record separate phase support and suffix hits
with the uniform-step rate as a descriptive comparator.
No timing failure excludes any family. Use no language model
or extra holdout-driven selection.

The initial one-value proposals left collisions on both
plant and target. Try one collision-directed algorithm
under the same fit/evaluation split. Pick a colliding pair,
choose a nullspace direction that separates it, and tally
the exact collision count for every move on that line.
Allow plateau moves and occasional randomized kicks.
Use six seeds, at most 12000 lines per seed, on both
datasets. Apply the same compacting stage to any solution.
Store the original run separately from this follow-up.

In a final projection, omit eye coordinates absent from
every linear equation from the collision search. They can
be filled from unused wheel positions after the constrained
coordinates are distinct. This is an exact reduction.
Apply the same six line-search seeds and budget to plant
and target. Fill omitted coordinates in eye-label order
using the sorted unused coordinates before any evaluation.
Report any blind plant failure and the identical prefix
compacting and suffix checks for valid completions.

## Pairing closure

For total unique decoding, the observed cross-bank step
pairs must be one-to-one. When two tied classes already
force the same step in one bank by linear elimination,
add equality of their steps in the other bank. Iterate
until no new equation is found. A resulting collision
would be a certified exclusion. Run this on the target
and the original eight-input plant, with the same known
wheel and fixed toggle coordinate. No new optimizer
budget or suffix-based selection.

## Pairing check on the other surviving policies

Apply the same implication closure to the six residual
cases from N589, including the two entry conventions and
the four-window-only alternatives. Audit the implication
premises and exclusion certificates via sparse row
elimination reconstructed from the raw positions.
No additional stochastic search.
