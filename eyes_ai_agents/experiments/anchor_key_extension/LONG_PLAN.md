# Continue both fitted keys towards the full panels

The 42-cell gates passed. Reuse the frozen exact 42-cell keys and the
unchanged heuristic, random seed schedule and per-stage budget. Advance both
datasets at depths 46, 50, 54, 58, 62, 66, 70, 74, 78, and 82. Stop each
series at its first nonzero loss. Run Eyes only through the longest passing
control depth. Use all nine panels, still raw 1 external to the header.

The original planted cipher supplies the first 64 cells. Continue its known
key using independent seeded readable heads after cell 64. All branches of
the target prefix trie have already diverged by that point. No target
observations select the continuation. Independently check the extended
planted data and returned keys. At most 19.2 million proposals per dataset.
Every accepted zero is replayed, then frozen for checking beyond its fitted
depth. This stage assesses compatibility through depth 82 and cannot exclude
a cipher if the search fails. No target cells are historically unseen.
