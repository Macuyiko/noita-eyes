# Prefix packets dealt alternately to top and bottom

For input rank h, emit deck[h], then take the first h+1
cards and deal them in their current order alternately
onto the top or bottom of a new packet. Put that packet
back on top of the untouched remainder. Test both
choices for the first top/bottom operation. Each input
is a fixed reversible position permutation and is
uniquely decodable from the current deck and emitted eye.

The initial deck is (a*i+b) modulo 83, with every nonzero
a and every b, 6806 keys. This is a restricted initial
key hypothesis. Permit any noncontiguous set of input
ranks. Fit on the first two thirds of each full panel,
with either raw0 included or external. A key compatible
with a plaintext alphabet cap41 must use at most41
ranks over all prefix panels. Record all keys' support
counts and first violations. Freeze the selected minimum-
support key before measuring suffix new-rank coverage.
No language score or equality policies are imposed.

Generate two fresh affine-key plants for each variant
and framing, using a frozen noncontiguous 37-rank set.
All6806 keys are tested on each plant with the same
budget as the actual corpus and a fixed N234 copy/bigram
control. The true key must replay all positions; require
a recovered key to reproduce at least90 percent of
reserved input ranks before treating the attack as
calibrated. Keep all exact keys tied at the support
threshold. Validate mechanics with an independent
literal packet implementation and inverse maps.
All actual and control ciphertext previously exposed.
