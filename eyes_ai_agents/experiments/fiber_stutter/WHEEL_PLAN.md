# Cyclic and dihedral moves on 28 triples

Each relative map acts on group numbers modulo 28 by a translation
or reflection. Within-group moves are arbitrary. Fit the same four
maps as N577. An equality along a known edge imposes
group(y) = sign * group(x) + offset (mod 28). This assumption holds
for a wheel with plaintext-driven direction as well as for a wheel
using shifts alone, if the group-level updates are equivariant and
the compared plaintext is identical.

First use a direct necessary capacity check. If the stutter is a
translation, or a reflection whose fixed groups are forced to one
residue, group equalities propagate through all maps and inverses.
Then solve the full occupancy model for each family with one
worker and a 12-second limit, using the same model for planted
controls with randomized coordinates and sparse edges of the
same sizes. Report replayed witnesses and exact exclusions only.
Four old exposed windows are used, and a stutter-drop sensitivity
check uses the same caps. A known-coordinate control checks
encoding separately. No new language or plaintext assertions.
