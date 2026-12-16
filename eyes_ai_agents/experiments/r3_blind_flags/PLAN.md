# Recover a trigger map while inferring its schedule

Use the same two exposed arbitrary-map controls as N1177. Supply the
starting deck, ordinary stride, width and landing. Do not supply any
training or reserve trigger flags. Fit the 795 body cells on seven panels.
Replay the frozen key on W4/E5 only after a physically valid full training
candidate is selected. Exact keys and all 232 reserve heads are the
calibration success criterion. Load all 1,036 previously exposed Eyes cells
to pin the panel template. No historical starting deck is assumed.

Encode one unknown permutation and one Boolean per training trigger flag.
The root fixes the first ordinary run and its first trigger. Include the
universal orbit and paired-return exclusions from N1174, compiled from
ciphertext alone. Learn live card positions only when a SAT candidate
disagrees with physical decoding. For any hypothetical schedule history,
the post-trigger position of an observed card is defined unconditionally
by the same map on its parent position. The read window is guarded by the
exact preceding flags, and the current flag selects head zero or ordinary
heads. Refine from the first disagreement on each panel through the next
seven cells. A learned constraint must hold for every valid map and flags.

Use CryptoMiniSat 5.18.0 with 16 workers and one persistent instance per
control. Stop at a full physical training witness, at 48 refinement rounds,
or at 120 seconds overall, with up to 15 seconds per native call. The full
training witness is selected before evaluating the reserve. Verify learned
windows on literal tiny decks, verify every saved key and hash the formula
updates, logs and source. No candidate reaching a time cap is a mechanism
exclusion. No real-data fitting occurs without an independently justified
starting-deck hypothesis.
