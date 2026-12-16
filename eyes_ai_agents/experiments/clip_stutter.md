# N2141. How many input differences do the stutters require?

Common arbitrary circle, common origin at raw 1, raw 0 hidden. Read h in 0..81
after removing the previous card, restore, then move origin by S[h] in
{0,1,-1,16,-16} mod 83. No alphabet cap or cross-passage ties. Compare
E1/W1 raw [1,50) and E4/E5 [1,43), zero based header inclusive, all exposed.

The first input difference must occur by 25 or 21 respectively. Otherwise the
literal match at raw 1 would synchronize the two states and keep them together.
No assumption of identical prefix inputs is needed.

Within any uninterrupted equal-input interval the origin difference D stays
constant. The difference e between the physical read offsets (before adding
the origins) is -1, 0 or 1 because only one card is skipped. Zero is absorbing
since the next hidden offsets agree. A literal match needs D+e=0 mod 83.
If a match gives way to a mismatch then D must be +1 or -1. Through the
last match all e are nonzero, with one sign for matches and the opposite
for mismatches.

* A sign reversal moves the first output rank by the old e. Indeed, the
  previous offsets after turning must straddle the new input index without
  wrapping, so the two relative read positions trade places. Two flips in a
  row force the first panel to repeat at lag two.
* For the same nonzero sign to persist, the two adjacent previous offsets
  must instead wrap across 82 and 0, so S[h]=h+1 at the earlier cell.
  For five identical signs, the first four reads therefore lie at a fixed
  offset (0 or -1) from their respective next origins. The first three
  successive rank differences are nonzero turns. Three members of
  {1,-1,16,-16} cannot sum to zero mod 83.

E1/W1 [32,47) has a match then a mismatch, then five matches at [42,47)
with 48,42,19,48,13. The lag-three repeat violates the second rule.
E4/E5 [27,30), [34,39), [40,43) each contain a match giving way to a
mismatch and a double flip through the final match without the required
lag-two repeat. These disjoint cuts each require another input difference.

Run python -B experiments/clip_stutter.py to verify the cuts, 2000 generated
same-word controls, and saved keys via independent removal and replay.
The JSON records hashes. The keys prove separate exact minima 2 and 4,
and joint upper bound 7. Joint 6 remains open. No uniqueness or prediction.

CP-SAT witness construction used fit with tasks (case, list of edit tuples).
Separate E1 used (25,33), default table rule. Separate E4 used (21,28,36,41),
flex=True and phases {("E4",t):1 for t in range(28,36)}. Joint used (25,33)
and (21,28,32,36,41), flex=True and phases={} (equal origins throughout).
All three used quiet=1. Auxiliary searches varied edit positions and phases
including unrestricted turns. Restricted failures and caps give no exclusions.
Only these openings were fitted. No language interpretation or 37-index claim.
