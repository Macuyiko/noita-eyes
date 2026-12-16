# The affine trackers cannot decode with all inputs available

All 4323 retained tracker and policy combinations fail
when every plaintext input must be distinguishable at
each state reached in the observed body. The failures
cover 723 full-entry and 1120 trimmed-entry trackers
with Caboose gaps 11/11, plus 980 and 1500 with repeat-only
Caboose. The repeat-only ties are shared by all gap pairs,
so the exclusion also covers adding any of the full
gap choices within this tracker family.

For any tied input, its observed transitions determine
the affine map on their source hull. If two such maps
emit the same eye from the same reached state, unique
decoding forces those inputs to be identical. We merge
their tied transitions and propagate this consequence.
The final merged class in every case is inconsistent
with an invertible affine map. No unvisited source state
or hypothetical eye outside the 83-label alphabet was
needed for the exclusion.

The published tracker also fails if all 625 states and
125 triples are allowed. Six forced joins suffice for
that certificate: the two endpoint ranks are five while
the joint rank is six. The positive affine plant survives
global propagation. Every rejected candidate's final
merge ancestry was independently checked by affine span
membership and the three endpoint/joint ranks. The
observed-path witnesses from N598 remain valid within
their weaker scope.

The result assumes a common raw-1 reset, a fixed affine
hidden-coordinate tracker and the stated plaintext ties.
State-dependent input availability, free resets and
nonaffine state updates remain outside the exclusion.
All 1036 cells loaded and the evaluation positions were
previously exposed. Hashes and raw certificates are in
total_affine.json.
