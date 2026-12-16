# Exact score, bounded deck-neighborhood search

Use the eight incumbent decks from each annealing case.
Enumerate all single center-label swaps for each retained
deck. Keep 48 lowest-scoring neighbors per parent, then
a global beam of 48 distinct, unexpanded decks. Use at
most 32 rounds. Omit the already solved plant start to
check whether the neighborhood search can repair other
planted incumbents. No score/model change. A zero-score
key must literally replay the full panel with all26 ties,
then freeze for all other actual panels. All cells exposed.
