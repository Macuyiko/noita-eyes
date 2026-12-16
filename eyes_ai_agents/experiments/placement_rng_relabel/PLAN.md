# Direct RNG stream with arbitrary relabeling

Use the exact N530 recurrence, quantizer and repeat rejection.
Allow any fixed bijection from 83 generator bins to eye labels
and any first state. A required interior ciphertext window must
have the same equality pattern as a generator window. Use E1
and the 24-cell body window with most repeat positions, breaking
ties by shortest distance between a repeated pair and then raw
start. A contradiction excludes either framing. Search every
nonzero state at the first selected repeated-pair position, by
parallel 1M-state blocks. Verify a known relabeling and exhaustive
small-range counts before target. All target cells were exposed.
There is no held-out key fit or significance claim.
