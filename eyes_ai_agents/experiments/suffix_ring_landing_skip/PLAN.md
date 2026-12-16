# Reversible landing-skip rule on glyph orders

Keep the two-output state (a,b), one 83-label ring and raw[3:] as
the emissions. From a, add u mod 83. If that lands on b, add u one
more time. Emit the result and retain (b,c). Restrict the global
active code set to disallow both u and 2u for nonzero u, which
makes the decoder unique in every state. Test zero as an ordinary
permitted code. Reversal and rotation of a ring preserve this
family. The global constraint allows up to 42 codes.

Enumerate exactly the 2,880 N934 glyph-derived rings for all cases.
For each fixed ring check existence of a global code set first on
all 1,009 emitted cells with no ties, and separately with all 93
N933 ties. The two candidates for each cell are its normal jump
and, when b is the midpoint of a and c, its landing-skip jump.
Intersect tied candidate sets. Check their unary/binary codebook
constraints with 2-SAT. Report maximum pairwise tie compatibility
as a separate relaxation. No numerical key lookup outside these
ring orders. Hard wall guard 120 seconds per case.

Generate two complete deterministic positives at the same panel
lengths/openings and tie locations, using the N934 lexicographic
and Gray control keys and new seeds 942000, 942001. Use zero and
the 41 even powers of 2 modulo 83, sampled uniformly per tied
input class. Both true rings must be recovered among the accepted
charts. Replay every accepted witness forwards and backwards.
Preflight checks the inverse, ambiguity rule and candidate sets
against brute force on small prime rings.

Hash inputs, exact keys, ring inventory, model code and results.
Coordinates zero-based, header-inclusive, half-open. Entire Eyes
corpus is exposed and loaded. This is a finite key-family test
with no arbitrary-ring or plaintext claim.
