# Early and late Caboose repair together

The fixed schedule inventory has disjoint contradiction sets,
offsets {4,6} at the common fork and {16,21} at the tail.
Test all four ways to omit one from each pair, leaving the
other 22 equalities intact. Use both gap hypotheses and every
N567 seed. First project onto the six retained early ties,
with arbitrary bridge bits and no distinct-card requirement.
Exclude a seed only on infeasibility, never on UNKNOWN.

Run exact full post-fork solves on seeds that pass the
projection, with one starting deck and one class map. The
projection uses five seconds and the exact solver uses 12.
Before targets, verify a literal common-fork control with
the fixed moves supplied and the same subset of ties. Stop
at a first key per policy, replay it and freeze it before
checking the earlier common opening. All data was exposed.
