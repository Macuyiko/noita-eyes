# Cut-and-reverse across the opening splits

On all nine raw[1:27) openings, the 260 N557 reflection
representatives give two infeasible cases, (12,31) and (21,21),
and 258 UNKNOWN. No key was returned. An alternate domain-pruned
encoding using the same solver reproduced both infeasibilities.
No external proof certificate was checked. These exclusions concern
the common-reset, raw0-external, full-reserve model with automatic
no doubles. No plaintext equalities were supplied.

The primary encoding recovered the eight-slot synthetic plant
and its renaming. It capped on the 39-slot plant and its renaming.
The preregistered gate required one original plant, so the sweep
ran. The domain-pruned calibration also recovered only the
eight-slot plant. Its separate three-case target gate was withheld
as specified. That encoding was used afterward only to cross-check
the two recorded exclusions. There were no target keys to score
on the reserve.

## Conditional single-input split

With common reset, two identical ciphertext prefixes lead to
identical decks. At their first differing eye the inputs must
differ. If all subsequent inputs are identical, the relative
label map stays fixed. At the split the two updates are either
equal or differ by a reserve reversal, so that fixed map must
be an involution.

All 18 eligible panel pairs fail this test within the first twelve
post-split cells. Ten fail earlier than the ordinary bijection
test. For example, after the W1/E2 split at raw25, raw27 gives
30 → 52 and raw28 gives 52 → 9. An involution requires 52 → 30.
The ordinary bijection remains possible over the tested 12 cells.
Under this specific cipher, at least one additional input must
differ by raw28. The test does not assume which later input differs
and does not reject the cipher when further differences are allowed.
The literal plant and global relabeling checks pass. A separate
relation audit reproduced all 18 certificates.

All 1,036 corpus cells were exposed. Raw coordinates are zero-based,
header-inclusive and half-open. Exact inputs, code and generating
key hashes are in the experiment outputs. No full key or plaintext
was recovered.
