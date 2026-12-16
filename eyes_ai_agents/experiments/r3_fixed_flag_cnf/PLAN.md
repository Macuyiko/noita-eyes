# Boolean fixed-map recovery with known training flags

Use the same two exposed arbitrary-map physical controls and seven-panel
795-cell training split as N1176. Supply only training flags, width,
stride and landing. Keep W4/E5 out of encoding and selection. Infer the
same sound root and map domains with fixed-schedule projection. Both
permutations are unknown. No truth hints or relaxation keys are supplied.

Encode each live card position with slot selectors and a binary position.
Link one trigger map to every observed card path. For a selected incoming
slot, guarded equalities force the outgoing position bits to the shared
map row bits. Encode root, map and frame occupancy. Keep only the labels
observed in a subtree and their required ancestor positions. The model is
exact for the specified training flags and window. This is a new encoding
of the key synthesis problem rather than another CP-SAT run.

Use CryptoMiniSat 5.18.0 with 16 workers, one 90-second solver cap per
fixture and an independent parent deadline. Check a supplied-key positive
copy and exhaustive miniature root/map cases. Independently verify every
SAT model against its clauses and against a literal deck, then freeze it
before replaying all 232 reserve heads. Exact generating keys and reserve
heads are the recovery gate. These are exposed synthetic fixtures and
privileged flags. No actual Eyes schedule is supplied or fit. A cap gives
no incompatibility claim. Archive formula, solver and model hashes and
identify conflict-search activity using the retained native logs.
