# Rotating quinary rounds on the E4/W4 correspondence

The forward E4/W4 partial map cannot be a third, fourth or
fifth power of the same rotating three-digit round table,
under any permutation of the three digit coordinates.
Even the first 22 aligned cells rule out all eighteen
shared-table settings. The independent SAT encoding agrees.

Using separate tables for each round, three and four
rounds still fail on the target prefix. Five rounds fit
the full target map for all six coordinate permutations.
They also fit at least one setting in every one of the
sixteen graph-preserving relabeled controls. The first
prefix fit in each target setting gets zero of the seven
new reserve pairs. Six controls get one reserve pair in
at least one setting. Control branch caps are recorded
as unknown; no target setting hit a cap.

Each round rotates the directions and updates the third
by adding a function of the other two modulo five. The
model describes a direct ciphertext map, without assuming
equal plaintext. All target pairs and control labels were
retrospective. Reversible plants passed for each round
count and table policy, and every fitted target map was
replayed. All 1036 corpus cells loaded. Exact inputs,
settings, and hashes are in result.json.
