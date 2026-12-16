# Equal ranks can use different slots in OMIT_PREV

N1212 Part 2's arbitrary-deck search prunes candidates using equality
of physical read slots throughout H5 and W1S. That is stronger than
equality of the input ranks. This audit narrows the scope of the 1,308
completed NO verdicts to candidates with both equal ranks and equal
physical read slots in the tested alignments. The two capped cases
remain unresolved. Part 1's direct structured and seeded deck tests
use no alignment premises.

## What the omitted card changes

Let qA and qB be the slots of the previous cards at aligned reads.
Equal input rank p selects physical slots p + (p >= qA) and
p + (p >= qB). They differ exactly when one omitted slot lies on
each side of the rank boundary. For instance, p=1 with omitted slots
1 and 2 reads slots 2 and 1. Once the reads select the same physical
slot, applying the same update sends both newly omitted cards to the
same slot. All remaining reads with equal ranks then use equal slots.
Thus a rank-tied passage has a mismatching prefix of slots of unknown
length, followed by a common-slot suffix.

The audit constructs two exact 83-card examples from one starting deck,
ordinary left stride 1, trigger rank 0 and tail reversal. Each uses a
16-rank common word, and in each the slot difference occurs at the
first read only. One has an exact ciphertext isomorphism and repeated
labels. The other has different ciphertext repetition patterns despite
using the same ranks. An independent decoder recovers every source
rank.

## The two Eyes alignments

| Alignment | Observed predecessor labels, left to right | Left label paired to the right predecessor inside the window |
|---|---|---:|
| H5, W1[29:57) ~ E2[34:62) | 52, 64 | 48 |
| W1S, W1[33:66) ~ W1[63:96) | 0, 73 | 72 |

Under the full same-slot maps, neither preceding pair can share the
same slot. A solver insisting on equal slots from the first aligned
read therefore requires both omitted slots to lie on the same side
of its rank. Both windows start with a label pair that never repeats
inside the window, so that pair's different-slot case cannot be
dismissed by comparing it with a later occurrence of the same pair.

The native verifier reconstructs ranks after candidate packing.
Before packing, the H5 and W1S charts identify slots from a fixed
relative permutation. The final rank check cannot restore candidates
already discarded by that earlier restriction. A broader exact
screen could use the fixed slot map only after the first synchronized
read and enforce separate omitted-card rules on the preceding cells.
The existing arbitrary-deck negatives have not been recomputed with
that broader premise.

All 1,036 cells were loaded. Positions are zero-based and
header-inclusive. The first audit assertion assumed both predecessor
labels were absent from their respective windows. The observed
right-hand predecessors recur, and the checked claims above use
their observed partners. The N1212 audit replayed its frozen reports
successfully.
