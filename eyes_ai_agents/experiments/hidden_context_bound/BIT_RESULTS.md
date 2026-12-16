# A single eye can drive the hidden bit

Start all nine panels with bit zero at raw position 1.
Flip the bit whenever one designated eye is emitted.
With full four-window ties, exactly four single-eye triggers
survive: 11, 30, 63 and 82. All four replay the full corpus
with observed-path deterministic reversible partial tables.
The tables use 16, 17, 15 and 16 input codes respectively.
They visit 165, 155, 161 and 160 distinct states.

The full-policy tied-input permutation constraints reduce to
three independent affine parity equations in 83 toggle flags.
The entry-trimmed policy gives one equation and twelve viable
single-eye triggers. Both affine spaces are unchanged by every
Caboose gap pair and by the repeat-only Caboose policy. These
ranks measure the equal-input transition constraints, without
claiming every solution has a compact decoder. Of the 6974
sparse or complementary candidates per policy, no zero-toggle
key passes either joint policy. The three long windows without
the stutter give ranks one and zero, respectively.

The general eye-only two-entry function and flip-only models
both found replayed witnesses for all tested combinations of
policy and shared/free initialization. Known and blind parity
plants passed. A reset plant passed with reset enabled and
failed in the flip-only model when its states were pinned.

The hidden-bit update is simple and deterministic, but the
input-to-eye transitions in these witnesses are still fitted
tables. No key or language mapping was recovered. All 1036
cells and candidate windows were already exposed. Receipts
bit.json and sparse_bit.json record the models and hashes.
