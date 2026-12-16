# Eye-addressed transpositions

The emitted value v addresses numeric slot v. Swap it with
(v+d) modulo 83 after each read. Test all 82 nonzero d, both
with fixed orientation and with the sign reversed in phase one.
The phase toggles after 27. Initial positions of the cards are
arbitrary but shared across all nine panels. One head per symbol
and phase. Check full139 and both repairs.

With the prefix permutation known, each assumed read equality
relates two reset card positions by a bijective map. Choosing a
position for one card forces every other position in its component.
Try all 83 root positions, rejecting inconsistent paths or duplicate
positions. An empty component domain falsifies the branch. Report
open if all components have a candidate, without claiming joint
placement or a decoder. Reconstruct every reported empty domain
using an independent physical permutation replay.

Budget 164 rules per policy, no randomness or prediction split.
Use a generated common reset and consistent physical read groups
to check recovery of the planted root positions. Also use a
fixed-point-free self-edge as a negative control. All 1036 exposed
cells, raw 0 external.
