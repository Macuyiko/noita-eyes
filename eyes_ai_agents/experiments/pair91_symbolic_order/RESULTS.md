# Ranked pair cipher with a cyclic numeric starting deck is excluded

Use the N1074 fourteen-card pivot construction with all 78 nonpivot
selector pairs, forward three-cycle determined by the two position ranks,
and a common starting deck. The 83 observed eye labels are mapped to
strictly increasing ranks among 91 possible card pairs. Test both lex
and colex ranks with all placements of the eight unused ranks. No
plaintext equalities, cribs or language scores enter the test.

## Fixed-deck closure

Test all 28 cyclic cuts of the increasing and decreasing initial deck
in each of the two rank conventions. The first pass treats raw 0 as
external and uses all 1,027 body symbols. The second encrypts raw 0 too
and uses all 1,036 symbols. Every panel resets before its first
encrypted symbol.

All 56 combinations of rank convention and fixed deck are excluded in
each of the two framings. The compiled search counts 15,704,552 nodes in
the external framing and 5,877,158 nodes in the ordinary framing. The
largest case took 851,851 nodes, below the preset 20-million-node cap.
The separate paused-and-resumed Python follow-up checked the 47
formerly capped external cases with a 600,000-node cap and closed 46.
The compiled pass closes the last case too.

At a search node, each unfinished panel has a concrete deck and a
frontier symbol. Bounds for a symbol's offset come from rank choices
made so far and monotonicity. Each panel discards offsets whose
decoded pair contains its pivot. Intersect those possible offsets
across panels currently needing the same symbol. Branch over its
entire remaining domain, then propagate monotonicity and replay.
Every chart under each fixed deck is covered by this procedure.

For calibration, the two N1074 plants with a supplied increasing
deck both recover the exact original chart from the first seven
panels. They replay all 1,027 cells including the frozen two-panel
reserve. The Python audit replays the planted solutions and
recomputes each of the 112 complete target searches with an
independent representation of chart bounds and card positions.

## Arbitrary starting deck experiment

The separate symbolic-order prototype shares literal prefix-tree
states across panels. Instead of fixing positions, it records the
comparison of the two initial slot identities currently occupied
by the read cards. A cycle of comparisons rejects the branch. At
a leaf a topological order fills in the deck. Either solver outcome
retains the rank chart model above.

At 30,000 nodes per initial pivot, both seven-panel blind plants from
N1074 capped. The corresponding known-chart, unknown-order controls
also capped. Four five-card exhaustive oracles agree with the
prototype. The arbitrary-order target remained gated. This attempted
recovery is separate from the certified fixed-deck closure.

The full corpus was previously exposed. Evaluation reserves apply
to the two reused controls. All coordinates are zero-based,
header-inclusive and half-open. Receipts pin the corpus, exact
charts, code, and prior test artifacts. Arbitrary initial order,
other chart conventions, and the historical plaintext remain open.
