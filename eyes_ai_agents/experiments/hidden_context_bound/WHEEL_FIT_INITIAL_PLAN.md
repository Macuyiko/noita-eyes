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
