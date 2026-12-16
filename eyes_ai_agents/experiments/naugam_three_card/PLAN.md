# N881: full-trace three-card necessary projection

Frozen before implementation and evaluation, 2026-11-17. Original Naugam:
83 distinct cards, common arbitrary initial deck before raw0; emit deck[h],
swap h,(h+34)%83, rotate right7; h in [0,41). All nine full panels, 1036
symbols, no plaintext equalities, nonce, crib or language. Full physical
update is reversible; this deliberately lossy projection need not be.

Track the three most frequent ciphertext labels, ties by ascending label.
Apply that selection separately and identically to actual and exposed N880
control (same source827000 key and inputs, reencrypted D34/S7). One triple
per dataset, no sweep or changed selection after outcomes. Track ordered
distinct positions; untracked output identities are forgotten. At tracked
outputs the head is forced; at untracked outputs it must avoid all three
tracked positions, and can touch at most one tracked partner. Enumerate
exact successors, not an unjustified always-present untouched option.

Backward DP over every panel independently; intersect root relations. This
relaxes common choices across prefix branches and untracked identity across
time. Empty complete intersection is a necessary-model contradiction for
this fixed scope; nonempty support is not a physical key or plaintext.

Calibration: exhaustive projected-state/head enumeration on small p5/p7
instances, including D0/S0 and small K, against vectorized DP. Preserve
planted full physical trajectories and roots. Tracked adjacent-double
negative must reject for universally no-double settings. No unknown-key
recovery claim: projection supports are the exact object being computed.

Independent C implementation constructs every transition by literal head
enumeration and full coordinate swaps; compare EVERY packed state at EVERY
layer with independently vectorized Python recurrence. No sampled-only
certificate used for an empty-root conclusion. Same 300s per dataset per
implementation, no partial result used as rejection; 900s outer guard for
whole producer/checker. Sequential runs, native table computations may use
one core; this is finite enumeration, not a SAT portfolio. No native SAT.

All actual/control data and prior S7 outcomes already exposed. Full fit, no
held-out evaluation or p-value. Exact corpus/control/key/input/code hashes
and zero-based/header-inclusive/half-open convention recorded in result.
Historical N827 two-card test used D33/S8 and prefix-tree Hall coupling;
this new triple test changes arity and parameter, and relaxes prefix sharing.
No claim of globally dominating that test. Full original corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
