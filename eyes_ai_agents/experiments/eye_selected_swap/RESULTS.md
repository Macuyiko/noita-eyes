# Arbitrary eye-selected transpositions

Allow every eye and phase to choose its own arbitrary pair of
slots, or to leave the deck alone. Use a common reset and one
read slot per symbol and phase. Inverse slot transport reaches
a collision-free fixed point under all three equality policies.
No context is forced to contain two transpositions by the
moved-pair test. The endpoint propagation pass found no forced
pair from which to propagate. These relaxations leave physical
key existence and unique decoding open.

A separate global constraint is stronger. Before the first 27,
all reads are in phase zero. For two assumed equal reads in this
phase, the initial slots of their emitted cards must lie in
one orbit of the phase-zero updates. A transposition can add
only one edge to the graph on initial slots. The required
co-orbit links connect 76 cards under each policy. The spanning
forest and independent component traversal give the same
75-edge lower bound. Since the phase has 83 possible eye
values, at most eight of the choices can be lost to identity
updates or duplicate transpositions, counted together.

The independent transport audit checked anchors and replayed
all unions. All 1036 exposed cells were loaded. Raw 0 is
external. Transport uses body index t equal to raw t+1, and
the forest is zero-based raw, header-inclusive. Hashes are
in result.json, support.json and rank.json. No key or prediction
was evaluated.
