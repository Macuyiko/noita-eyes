# Exact snapshot matching removes no extra card positions

Every one of the 1,045 deck boundaries in the complete Eyes corpus
admits a perfect matching between cards and viable slots at D=33,
right S=8 and K=41 with an unrestricted first head. Every surviving
card-slot pair belongs to at least one such matching. The matching
filter therefore removes zero additional edges, even with a shared
initial deck. The same outcome holds for both full N913 controls.

Independent card trajectories rule out initial slots 66 through 74
for label 66 on the Eyes, leaving 6,880 possible card-slot pairs at
the shared root. This is the nine-edge reduction already reported by
N909. The new interior matching check leaves it unchanged. Results
reach a fixed point on the second sweep in all three datasets.

Each card's path uses exact one-card transitions for its known
emission times, and each snapshot enforces distinct slot occupancy.
The relaxation allows the cards to use different swap choices in the
same step. Matchings here cannot be read as complete trajectories.
This run addresses the occupancy condition at these parameters and
leaves full model compatibility and the plaintext unresolved.

The independent checker regenerated 260,205 domain masks from explicit
swaps and found a perfect matching with a strongly connected alternating
graph at all 3,135 snapshots. That verifies each surviving edge can
appear in some matching. The producer also checked tiny matching and
swap cases and preserved both full planted trajectories at every
boundary. All data were previously exposed. Full datasets, source
keys, scripts and plans are hash recorded, with zero-based raw
header-inclusive, half-open coordinates.
