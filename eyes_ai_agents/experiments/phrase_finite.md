# N2216. How different must the two moves be?

All N2213 template panels exposed. Zero-based raw positions, common deck at raw 1. Each input reads a fixed slot then applies its assigned slot permutation A or B. Let r count the slots on which A and B have different destinations.

## Direct bound from W1 and E1

At any time match the labels currently in corresponding slots of the two decks. This gives a permutation P from W1 labels to E1 labels, initially identity. A common move preserves P. Different moves replace P by Q with exactly r changed arguments, since the two moves match at exactly 83-r destinations. Equivalently Q composed with the inverse of P moves r labels.

The template gives common inputs in [29,50) and [51,57). Therefore each interval has one correspondence, observed in part by the two reads. The unequal pairs are

    25->40  26->51  54->65  20->26
    26->31  59->5   77->24  64->3   79->59

There are 15 distinct endpoints. Both endpoints of any nonidentity pair must have been moved by at least one of the relative changes since reset. Moreover the change at 50 must move 51 to 31, so label 51 occurs in its support and also in the support of a previous change. Thus the sum of support sizes is at least 16. This also applies to more than two moves if each step uses its own pairwise distance.

Under this template before raw 57 there are at most five possible differing moves (25 through 28 and 50). Consequently even unrestricted binary schedules require r >= 4. In N2215's 202 guarded survivors exactly two moves differ in 148 schedules and three in 54. This forces r >= 8 and r >= 6 respectively. These lower bounds do not assert attainability. The local argument does not require the no-doubles guard. Selecting the 202 does.

## Finite deck attempt

Use the full three bodies. Join slot variables as in N2215, also marking all post-emission landings including final ones as unreadable. Name slots by their raw 1 cards. Branch on a largest unassigned component and try all root labels with rollback, propagating forward and inverse transitions. Cap at 1000 DFS nodes per schedule. All 202 UNKNOWN. All 12 generated controls also UNKNOWN without the key. Pinning the known permutations via trajectories recovers all 12 and Python replays the extracted keys and checks the guard. This tests consistency only. Blind recovery failed and there is no new finite-deck exclusion.

Compile phrase_finite.cpp with g++ -O3 -fopenmp -static into tmp/phrase_finite.exe and run python -B experiments/phrase_finite.py. JSON records source and input digests, the per-mask support bounds and trial results [mask,status,nodes,depth,key]. Status -1 means capped, 1 means replayed. Key uses two 83-entry forward maps (-1 for unneeded edges) then read slots in W1,E2,E1 order.
