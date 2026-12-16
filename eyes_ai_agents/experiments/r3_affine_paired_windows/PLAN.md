# Exhaust fixed affine trigger rules in the paired stutter windows

Use all legal affine trigger permutations G(j)=u*j+v modulo 83 and
normal strides at widths 27 and 37, with structural no doubles.
Use the two proposed shared-trigger pairs from N1155. Independently
test E4/E5 raw [32:40), then E4/E5 raw [25:44), then E1/W1 raw
[25:40). Start each window from a free common deck. If a fixed
parameter has no compatible trigger schedule in any one window,
it is excluded under that shared-shape premise. Surviving local
schedules and starting decks may differ between windows.

Branch only at equal-output columns. Transport the affine origin
state exactly throughout each branch. Intersect origin slots for
every visible label and enforce a final perfect matching. Enumerate
all legal parameters with no node or wall-time cap; store the first
witness mask per tested window, or the index of the first exact
failure. Run the stages in that fixed order. Compare with the
N1092 full-corpus one-card domains where available. Their survival
is a separate necessary test, not a recovery gate.

Use one fresh physical paired control per width with an arbitrary
starting deck and supplied true shape. Retain their generating
parameter and independently replay all their cells. Audit the local
window calculation with a separate physical order/matching procedure
on a prespecified stratified sample, including at least eight
parameters in every nonempty width/status stratum. All target cells
were previously exposed. Load the full Eyes corpus and use standard
raw coordinates. No plaintext or language inference.
