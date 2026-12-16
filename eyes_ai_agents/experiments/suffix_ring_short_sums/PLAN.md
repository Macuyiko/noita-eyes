# N929 short signed sums of ring jump equations

For the N927 model, a triple (a,b,c) has jump
q(c)-q(a)-e modulo83, where e indicates that b is on the open
clockwise arc from a to c. This representation is used only as a
congruence. For a return a=c, e is zero. Every tied pair therefore
gives a signed rank equation modulo83 whose right side is a
difference of two indicator bits.

On both complete N927 controls and the full Eyes, enumerate all
signed sums of one, two and three distinct entry equalities, up to
overall sign. This covers each of the seven nonempty policy subsets
in the same pass. If the rank side reduces to a single rank
difference, cancel identical indicators exactly, then bound the
remaining possible difference on the ring. Record the tightest
bound for each label pair and a raw-cell certificate. Combine the
bounds by shortest paths. An impossible count of distinct labels
within distance r of one label can refute that policy under the
model. Compare direct and combined bounds. No assumptions about
language or alphabet cap, plot fitting, or key search.

Use exact packed integer arithmetic with digit range large enough
for all signed sums and check against independent sparse expressions.
Check every surviving bound against the generating control rings and
the H2 witness for that policy. A target exclusion needs a verified
certificate. Load all 1,036 cells of each dataset. 60 seconds per
dataset checked between widths, no retries. All data exposed.
Record input/code/key hashes and raw zero-based header-inclusive
coordinates. No use of captured plaintext.
