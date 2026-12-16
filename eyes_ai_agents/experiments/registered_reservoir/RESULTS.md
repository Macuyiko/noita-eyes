# Reservoir under registered-window policies

Neither the late Caboose-only test nor any of the four
registered-window combinations returned a decision within
20 seconds. These policies keep either the E4/E5 window
starting at E4 raw 57 or the one starting at raw 68, together
with the other two registered windows. Each is checked
with both proposed Caboose gaps, using no legacy groups.

The first-use constraints are weaker than in N485.
Late Caboose alone forces 27 initial cards hidden. The
three-window combinations force 44 with the raw-57 window
and 40 with the raw-68 window, independent of the Caboose
gap choice. These are necessary conditions, not head counts
for a recovered key.

The constructive late-Caboose attempt restricted active
labels to the ten that survive both the legacy and Caboose
first-use screens. The one-hot prefix search timed out.
The direct branching-state encoding excluded that ten-label
domain. This does not exclude a Caboose-compatible key with
other initial active labels. It also does not transfer the
legacy-policy contradiction to the registered-window policies.

The independent checker rebuilt the registered and Caboose
components, checked raw repetition patterns, and reproduced
the hidden-label bounds. All 1036 cells were exposed, raw0
external, body indices internally. No plaintext, key or
prediction split. Inputs and programs are hashed in the
result files.
