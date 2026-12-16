# Frozen triples on Caboose

Load the N577 width-three witness without refitting and score three
maps from the first E2 copy to the other three. Use 24 normalized
positions and the four independent W1 gap-11/12 combinations from
N575. Secondary analysis uses only the ten frozen N576 repeat offsets.
Count unordered distinct edge pairs for which same-fiber membership
differs between endpoints. Zero is required for exact transport.
Select the gap minimizing the same count in each target/control.

Use 1024 global alphabet renamings and 1024 stratified renamings of
the evaluation data with the key fixed. Both preserve repetition
and all shared-label coincidences across copies. The second also
preserves each label's domain and image membership in each of the
four fitting maps. Score all four gap choices with the same budget.
These are retrospective controls because Caboose and overlap with
the fitting windows were already known. Replay known planted fiber
permutations and independently compare the target zero test with
partial-map injection at fiber level. No fitting or optimizer.

## Exact refit diagnostic

Separately check whether any width-three partition can fit the four
training maps and the evaluation maps jointly. This is a feasibility
test, with no gap selection past the four registered cases and no
new prediction. Test full and repeat-only policies. Deduplicate
identical edge sets. One six-second worker per distinct case. The
same exact encoding's known and blind planted controls are in N577.
