# Whole-state recovery and forced reversal intervals

Neither seven-bit solver recovered a blind original or renamed
115-eye plant for either Caboose gap. The forward route used a
20-second limit. The factored backward route used 25 seconds
and reused 475 steps for gap 11 and 473 for gap 12. Literal
single-step checks and adjacent-double negatives passed. Both
corpus gates were withheld. The test does not exclude either gap.

A separate rotation-only calculation gives an exact lower bound.
With K=S=39, cuts alone cannot cover the three W1 appearances
of eye 64 at raw54, raw59, raw68, or the three E2 appearances of
eye 77 at raw61, raw73, raw100. In both triples every pair has a
possible initial slot, but all three have none in common. Thus
W1 raw[54:69) and E2 raw[61:101) each require at least one
reversal. The minimum in this interval relaxation is two for
either Caboose gap, even with tied update bits.

Across all nine bodies, there are 34 inclusion-minimal
cut-only impossible windows. A verified set of 21 disjoint
update intervals gives a lower bound of 21 reversals across the
corpus, without any assumed plaintext equalities. The simpler
pair-only Caboose model allows zero and therefore misses the
two triple constraints. Its full-corpus optimization timed
out with a candidate of ten and lower bound zero.

The exact interval inventories are independently checked by
literal slot matching and a separate audit of the disjoint
interval certificates. In rotation_result.json the pairs are
slice-local inclusive read endpoints [a,b]. They require
an update in the local half-open interval [a:b). For the
full bodies the slice starts at raw1. For the local cases
it starts at W1 raw40 and E2 raw45. All raw positions in this
report are zero-based and header-inclusive.

The full 1,036-cell corpus was previously exposed. Exact input,
code and fixture hashes accompany the results. The interval
bound does not give a class map, a physical key, or plaintext.
