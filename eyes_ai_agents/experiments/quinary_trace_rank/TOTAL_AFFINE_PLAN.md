# Global input distinguishability for tracked affine moves

Use the N598 tracker candidates that passed affine transition
consistency for the full and repeat-only joint policies at
gap pair 11/11, both entry conventions. No new state fit.
For each tied input class, compute the uniquely determined
action on the affine hull of its observed source states.
If two classes produce the same visible eye from the same
source state, their plaintext input must coincide in a
total decoder. Merge their observed transitions and repeat.
Also merge observed singleton routes when forced. Reject
only when a merged class has no invertible affine extension.

Primary test uses only source states reached on the observed
body and any next eye from the 83-label alphabet. It assumes
all input symbols are available at those states. Save raw
merge and rank witnesses for exclusions. Compare counts
with an unrestricted 625-state, 125-eye version only for
the published tracker and a positive plant. Check the
plant with a known reversible affine input family and
independent literal checks of each forced equality.
No time budget beyond finite candidate enumeration.
All target alignments and corpus positions exposed.

For all rejected trackers, audit only the ancestors of
the final contradictory merge. Check each collision point
by independent affine span membership on the joint
source/destination coordinates. Check the final bad
class by three augmented row ranks. Retain representative
full traces and counts, not redundant copies of each tree.
