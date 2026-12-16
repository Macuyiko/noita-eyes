# Direct completion under the static homophone policy

For every one of the 144 fixed N1150 placements, optimize only the
unassigned 25 ranks. Use two deterministic annealing starts, 30,000
transposition proposals each, starting from the best random completion
and a fresh seeded draw respectively. Score the exact number of
connected latent code components under the fixed 88 ties. Resolve ties
in favor of fewer latent codes in the largest component. Penalize one
lost component by one unit and one extra code in the largest class by
one twentieth. Keep the best visited chart and audit it by direct
replay. Compare to the random baseline with no claim of an optimal
completion. This deliberately fits every equality, so readable output,
compactness and range of class sizes must be distinguished from a
prediction of unseen data. No language or historical key is inferred.
