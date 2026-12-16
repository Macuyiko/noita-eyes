# Closed reversible two-eye register

Starting from the shared literal warmup (66,5), each of the four
completed 37-input keys replays all 1,009 later eyes across nine
panels. Raw0 is external. Each input acts as a permutation of the
6,806 ordered pairs of distinct eyes. Given state (a,b) and input
u, the next state is (b,c), where c is read from the b-specific
matching for u. Each matching bijects the 82 possible a values
with the 82 possible c values. Matchings for different inputs are
edge-disjoint in each block, so the readout is locally injective.
Since c differs from b, adjacent doubles are impossible everywhere,
including at the transition from the common warmup.

The independently decoded keys honor all 153 generating equality
constraints in each full policy. Both trimmed keys honor all 87
fitted generating constraints. The frozen trimmed keys agree with
0/66 and 1/66 omitted constraints for gaps 11 and 12 respectively.
These omitted constraints were reserved from tie fitting only.
Their ciphertext eyes were seen and used in the fit. Constraints
share cells and are not independent trials.

The key is a 251,822-entry lookup. The small input alphabet and
reversible update show compatibility, while the size of the lookup
and the reserve scores provide no identification of the original
cipher. The fit used all observed transitions after warmup, on a
fully exposed corpus. Independent audit checks complete bijections,
readout uniqueness, full body replay, policy membership and hashes.
The input corpus has 1,036 cells in zero-based header-inclusive
coordinates.
