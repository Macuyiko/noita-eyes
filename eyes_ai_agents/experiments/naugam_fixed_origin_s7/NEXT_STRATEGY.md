# Post-run, UNEXECUTED lead: finite three-card projection over the FULL traces

N880 did not recover a key or exclude S7. This is a possible different
inference method, not a rescue/reinterpretation of either UNKNOWN result.
Read N827's exact two-marked-card DP and its controls FIRST; inspect ledger
for any already-tested three-card scope before claiming novelty or running it.

Fix three observed CT labels and track only their ordered distinct positions.
At83 cards there are83*82*81=551286 states, rather than83! root permutations.
Keep original fixed-window D34/S7/K41/common-reset/ordinary-first scope.
This is an abstract necessary projection, NOT exact full-key recovery.

For a tracked emitted label, its head is forced to its current position;
require that head in0..40, apply exact swap+rotation to all three coordinates.
For an untracked emitted label, enumerate all allowed heads not occupied by
one of the tracked cards. A head may passively touch at most one tracked
card. Therefore there are at most four distinct successor states (none or
one of the three passive moves), after the common rotation. Do not hardcode
that an untouched-head option exists in small controls; check the actual
head set. Duplicate positions remain forbidden.

Backward Boolean DP across EVERY CT cell gives allowed initial triples for
each panel; intersect over all nine common-root panels. An EMPTY complete
intersection refutes this fixed setting in the projection and hence in the
full cipher, subject to independently verified transition/DP correctness.
A nonempty set is only necessary support, never a compatible full key.
Untracked label identities/order are deliberately forgotten and can disagree
between steps; that makes the test a relaxation. Never call it exact83-state
recovery or infer plaintext from a support triple.

Candidate selection must be frozen, e.g. one highest-frequency CT triple
(ID tie-break), SAME selection rule and compute budget on target/control,
no posthoc triple sweep. Full1036 corpus and matched N880 positive control,
exact source/key/input/coordinate hashes. No universal-family claim from S7.

Before any large run: exact tiny abstract head-history enumeration vs DP;
preserve all planted full physical traces/true root triples; negative control
with a TRACKED adjacent double; independent implementation of every tested
initial state/layer result. Full-key root enumeration is only a soundness
control and can be STRICTLY smaller than the relaxed support. Freeze model,
falsifier, budget, selection and independent verification protocol. A killed
or partially processed DP is UNKNOWN, not an empty-root exclusion. Use a
guarded compiled/bitset implementation if naive Python is too slow; no large
old framework or executable dependency on the old workspace.
