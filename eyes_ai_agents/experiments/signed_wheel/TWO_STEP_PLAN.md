# Return-gap census for two arbitrary wheel steps

Generalize the return-gap condition to two distinct fixed rotations a and b,
which need not be opposite. Keep a contiguous read window and structural no
doubles, so each step must lie in `[K,83-K]`. No wheel order, directions per
read slot, start phase or text is assumed in the necessary projection.
Exhaust all unordered pairs from slots 1 through 82, both header framings,
and every positive width allowed by both rotations. For each pair and gap d,
enumerate `d*a + j*(b-a) mod 83` for `0 <= j <= d`. A return requires one
of those offsets to lie between `-(K-1)` and `K-1` on the circle. Keep a
minimum-width witness for each pair. Independently confirm the formula via
iterative sets of reachable offsets and an exhaustive tiny walk check.
This finite census is deterministic, with no solver cap or inferred key.
Every target symbol was previously exposed. Input is data/corpus.json.
