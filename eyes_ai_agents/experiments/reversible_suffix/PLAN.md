# Reversible literal suffix

Extend N365 to input-selected bijective state updates. The state is the
literal last k ciphertext symbols, padded with a distinct start marker.
Each state has injective deterministic readout. Given the same input,
distinct entry states must have distinct exit states. This lets a
collision reject a memory depth even when forward decoding is possible.

Scan all depths 0 through the maximum panel length, both starts, both
Caboose gaps and both tie policies. No fitted key or held-out target.
Close the assumed ties under forced equal inputs at identical observed
(state, output) pairs. Check both directions by exhaustive pair replay
within the resulting classes. Use tiny reversible and merging controls
before evaluating the previously exposed full corpus. Keep exact hashes
and a witness per excluded depth. Compatibility is only partial-table
consistency.
