# Lag-three returns under P4 and two swaps

Use N403's P4/0 common hidden destination, fixed heads and
involutions. For x,a,b,x, the a update places x in its read
head and the b update must move or leave it at the final
head. Since b does not emit x, its mandatory swap cannot
touch x. Therefore the optional transposition maps the
second read head to the fourth. Combine all such relations
and the N404 head inequalities. A required moved edge must
use the optional swap. Two required edges with incompatible
endpoints for the same middle symbol falsify two swaps.
Test all body windows once; check a physical positive and
a forced-incompatibility negative. Exposed full 1036 cells,
raw0 external, no fit or statistical inference.

## Complementary nonreturn constraint

For x,a,b,y with x distinct from a,b,y, if a and y have the
same fixed head, the b update must move x out of that head.
Its optional swap therefore touches that head. Check all
windows, and certify impossibility if three required heads
for one symbol are pairwise distinct. Verify on a planted
two-swap trace. Same data and no search beyond this scan.
