# Exhaust the affine warm-up closure of compact R3

Start from numeric card order. With an ordinary translation and a
fixed affine trigger, any hidden warm-up word composes affine maps
and leaves an affine initial order. Test the entire affine group
as a superset of reachable warm-ups. This addresses every warm-up
length, including the empty word, for that numeric representation.

Try all normal strides 0–82 and triggers G(j)=u*j+v with u nonzero
and v arbitrary. Test read width 42, which covers all smaller
widths because decoding and updates below the width boundary do
not depend on width. Do not require structural no doubles; the
observed ciphertext is the only repeat restriction. Test both raw-0
framings with a common initial deck. Load all nine panels and fail
fast on E1, checking all remaining panels for every E1 survivor.
There are no shared-shape or plaintext assumptions.

Enumerate affine initial orders through the first two E1 heads
and retain full joint witnesses or the deepest rejecting prefixes.
Independently enumerate by initial multiplier and first head,
compare every per-rule rejection depth, and verify physical controls
with an actual warm-up. Recover each control's generating rule and
chart among any full keys, with untouched W4/E5 checked on all
training witnesses. All Eyes data are retrospective.
