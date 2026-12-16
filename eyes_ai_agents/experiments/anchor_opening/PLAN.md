# Exact shared opening for the adjacent-anchor swaps

Test the community's adjacent two- and three-anchor motifs under an arbitrary
common root. Each head has one fixed anchor assignment. Emit the card at the
head, swap it into that anchor, then rotate the 83-card deck right by one.
The anchor sets are `{0,1}` and `{0,1,2}`. A translation covers `{0,82}` in
the two-anchor case. Reflection and translation cover left rotation by one.
This uses arbitrary scattered read slots, at most 37. Require the destination
after rotation of every used anchor to lie outside the read set, which makes
the tested cipher reversible with structural no-doubles. Unused anchors are
allowed. No isomorphic alignments or plaintext cribs are used.

Encode the common prefix trie exactly in CP-SAT. Each node tracks only the
cards read anywhere below it. Their root locations are distinct and each
edge applies the same fixed head-to-anchor policy. Solver witnesses must
replay with a completed 83-card deck. Infeasibility excludes the motif at
that framing and cap, while a timeout is unresolved. Retain presolve/search
logs and counts. Attempt prefix depths 3, 12, and 26 in all nine panels, with
separate resets before raw 0 and raw 1. Budgets are 8, 15, and 25 seconds per
solve with 16 workers. Extend only when the matching planted gate passes.

Generate two planted families and both observed prefix-trie branching
structures from deterministic seeds, with randomly shuffled common roots,
scattered 37-slot read sets, and fixed anchor policies. Same depths and
solver budgets as Eyes. Verify planted input replay independently and count
a recovered prefix witness as the gate for that depth, without requiring
root identifiability. Cross-check the encoding against exhaustive tiny decks,
including plausible-looking observations with no common key. Every target
cell was previously exposed. This is an exact compatibility test on the
stated prefixes, with no forecasting or plaintext recovery claim. The only
target input is `data/corpus.json`.
