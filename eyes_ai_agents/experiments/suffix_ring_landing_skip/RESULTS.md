# The landing-skip rule needs a different ring and fewer than 42 codes

Under this rule a jump from the older label advances one more time
only if it lands on the newest label. Each fixed jump is invertible.
Unique decoding for all states requires the allowed nonzero jumps
to be an independent set on the doubling cycle modulo 83. The
cycle has 82 entries, giving at most 41 nonzero codes plus zero.

## Glyph-derived orders

Every one of the 2,880 N934 ring orders is excluded for the Eyes
under this rule. Each forces at least 82 different codes from
cells with a unique possible jump, before imposing any aligned
input equalities. Each ring has a forced pair u and 2u.
The best order passes only 7 of 93 pairwise tie tests even when
ignoring the global code constraint.

Both full planted controls recover exactly their generating ring
within the tested chart family, up to rotation and reflection.
Each control has one surviving ring with or without ties.
The witnesses replay all 1,009 emissions and use all 42 permitted
codes. They skip a landing 13 and 9 times respectively. The
audit independently reconstructs all charts and checks the
forced-code exclusions and the full control decodings.

## Arbitrary ring with a maximum codebook

The ciphertext rules out 41 nonzero codes under this rule even
when the ring order is arbitrary. A maximum set on the doubling
cycle must alternate, and negation shifts by 41 places, so such
a set cannot contain both u and -u.

The full data go from label 17 to label 36 through two different
middle labels, 5 at E3[108] and 73 at W3[116]. They also go back
through 13 at W1[75] and 47 at E3[103]. In a fixed ring there
is only one midpoint between the endpoint ranks modulo 83.
At least one transition in each direction must therefore use
the ordinary jump, demanding both u and -u. No alignment or
alphabet-language assumption enters the certificate.

An arbitrary ring with at most 40 nonzero codes and zero remains
open. Both planted controls pass the same maximum-codebook
check. The two tests use all 1,036 exposed cells in each dataset.
Coordinates are zero-based, header-inclusive and half-open.
Exact model, key and input hashes are in the result artifacts.
No Eyes key or plaintext was recovered.
