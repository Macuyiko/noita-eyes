# Sparse selection did not predict the E4/W4 map

The five-table model can fit the prefix, but penalizing
nonzero entries did not help predict the seven new reserve
pairs. The target's warm-started search reduced the known
55-entry key to 54 entries and predicted zero of seven.
All sixteen relabeled controls found witnesses with 38 to
48 nonzero entries under the same search budget. Three
controls got one of seven reserve pairs. The optima for
the target and controls were not established. These are
bounded-search witness sizes, so they do not rank the
true minimum complexity of the maps.

On the eight-entry planted map, the solver certifies a
five-entry minimum for the prefix and predicts six of the
seven new pairs. The deliberately impossible zero-entry
fixture certifies a one-entry minimum. All selected keys
were replayed on the prefix before reserve evaluation.

The initial Windows Minisat22 call failed with a native
access violation. Replacing it with CaDiCaL restored
execution. The bisection and warm-started results have
separate receipts and frozen plans. The target and all
relabel controls were previously exposed. All 1036 corpus
cells were loaded. Hashes and split coordinates are in the
receipts.
