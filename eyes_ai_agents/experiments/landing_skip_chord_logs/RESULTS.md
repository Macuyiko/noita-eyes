# Chord loops constrain landing skips and close the four-skip case

Under the skip-on-landing model, all 93 proposed equal-input
matches jointly require **at least five distinct skipped trigrams**
in the tied windows. The proof covers arbitrary shared rings and
globally unambiguous codebooks of any size.

A jump has one ordinary chord, or twice that chord when it
skips. Discrete logs of the chord differences therefore change
by one for a skip and by 41 for a reversal. A loop of equal-input
relations must return to the same log modulo 82. Within each
connected component, two resulting input logs cannot differ by
one step, since the same codebook cannot contain both u and 2u.

The Eyes chord graph has five independent cycles and five
nontrivial local mode tables. It rules out skips on the literal
trigrams (6,13,64), (60,18,75), (65,41,23), (66,47,53) and
(69,74,21). One table also requires (57,65,41) and (64,63,6)
to skip together if either skips. The independent checker
enumerates all component assignments directly from the observed
trigrams. Both generating traces pass; neither has cycles in this
projection. The projection by itself admits zero skips for all
three cases.

Combining the five mode tables with the N945 additive rank
equations and midpoint constraints closes every cap from zero
through four for the Eyes. The completed cap-four proof has
11,555 visited states: 11,318 rank-collision certificates and
237 table rules. It took 47.12 seconds with a 120-second guard,
reusing 5,160 applicable previous certificates. N945's earlier
45-second attempt remains archived. This test changes both the
propagation and runtime allowance, so it does not isolate a
speedup. A checker-only missing field was corrected without
changing or rerunning either search.

The two controls retain the generating mode sets at two and
three skips. This comparison uses full exposed traces and does
not measure how probable five skips would be. The Eyes result
is conditional on the proposed input matches. Cases with five
or more distinct skipped trigrams remain untested. All datasets
use 1,036 cells, zero-based, header-inclusive coordinates and
half-open intervals. Hashes and proofs are in the JSON artifacts.
No Eyes key or plaintext was recovered.
