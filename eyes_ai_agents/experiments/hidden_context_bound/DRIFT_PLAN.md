# A fixed rearrangement before each wheel step

Separate the departure order from the arrival order. For bit b
and input p, the next coordinate is I_b(eye)+d_b(p) modulo 83,
then the marker may toggle the bit before using the appropriate
arrival order O. Each I and O is a permutation. A total decoder
requires the arrival marker coordinate to agree across banks;
normalize it to zero. Test shared steps and independent steps
with a one-to-one cross-phase pairing. This allows a distinct
arbitrary but fixed rearrangement in each phase before the step.

Freeze the single-eye trigger inventory from N588, separately
for each entry policy. Check all 12 deduplicated N577/N578
policies. Use finite modular elimination and N590 pairing
closure. Exclude a case only if a within-wheel collision
has a replayed linear certificate. Positive control uses a
shuffled reversible departure and arrival order with an
eight-input paired key and tied passages. Negative control
checks a known coordinate collision. No candidate optimization
or plaintext fit. All 1036 cells loaded, and all policies exposed.

## Compact rearrangements

Set I_b(x) = m_b O_b(x), with nonzero multiplier modulo 83.
A per-bank constant offset can be absorbed into its input steps.
Check all 82 shared multipliers and the two mixed sign choices.
Allow independent input steps per bank, so exclusions also
cover any shared-step subset. Freeze the four full-policy
triggers. Use the four N577 windows with no Caboose, with
repeat-only Caboose, and with all Caboose ties at gaps 11/11.
No claim for other full gaps from this subtest. Apply pairing
closure only after the plain linear screen passes. Stop after
1008 finite cases, no optimizer. The same recovery test as
above uses planted scalar drift, marker and paired steps.
