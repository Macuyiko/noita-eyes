# Bounded moves through variable-head edit alignments

Combine N357's output-only edit alignment with N1226's exact
minimum distance between two partial relative label maps.
A command has a fixed head and permutation. An equal-code
run emits a partial bijection. At each substitution the two
emitted cells supply no map edge. At each insertion/deletion
only one cell is emitted. Constrain the relative map changes
on the two neighbouring equal runs by the cap, but allow
independent map completions on the two sides of any middle
run. Empty matched runs permit adjacent edits. This is a
necessary relaxation of physical trajectories.

Find shortest paths for complete E1/W1 and E4/W4 at each
of raw 0 and raw 1. Test unlimited support; substitution
caps 0,2,4 with indels unconstrained; all edit caps 2,4,8.
Cap 0 means all competing substitutions share the update
and can still read different heads. An indel cap limits
the lone command permutation's support relative to identity.
Test all alignments up to 12 edits; report any greater
minimum as a lower bound. No language/alphabet or equality
policy. All nine panels are loaded from the sole corpus and
all cells were previously seen.

Validate N357's unbounded six on E1/W1 and cross-check path
feasibility with explicit partial maps. On small enumerated
relative permutations verify the relaxation never exceeds
the exact abstract trajectory optimum. Replay full 83-card
plants with known nearby updates and different reads,
including insertions. Relabel target labels as a control.
