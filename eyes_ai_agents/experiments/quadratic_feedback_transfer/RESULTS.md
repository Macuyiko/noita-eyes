# Cross-panel transfer test for quadratic two-symbol feedback

All four new homophonic controls recovered the planted key and all 230
reserved inner codes per control. Neither Eyes framing beat its matched
label-renaming controls on the reserved panels.

This reuses the reversible quadratic recurrence and 84 chart choices from
N1105. For each case, the scorer ranks 47,451,432 descriptions on the first
five panels. The top 32 are ranked again by equal decoded bigrams shared
between those panels and W3/E4, after subtracting the matches already forced
by identical ciphertext quads. The reserve score counts matches that cross
from the first seven panels into W4/E5, computed only for the frozen winner.
Duplicate ciphertext prefix transitions count once across all stages. Each
panel has two ciphertext primers after applying the chosen framing.

The four plants use independent primers and sampled passages from the same
pinned English source as N1105, with new seeds and 83 random homophones
allocated by frequency. They do not impose a no-doubles rule or the Eyes'
shared opening. One planted key was below the top training score, and the
validation step selected it uniquely. The plant reserve scores were 90, 85,
52 and 87 respectively. The original N1105 calibration failure stands.

| Frame | Distinct bigram positions across the three stages | Eyes reserve score | Matched control scores |
|---|---|---:|---|
| Ordinary | 544, 237, 228 | 25 | 26, 20, 51 |
| External first symbol | 495, 227, 192 | 16 | 15, 35, 23 |

The full input was the 1,036-symbol corpus, with the nine external symbols
omitted only in the second frame. Positions are zero-based and
header-inclusive. The split is retrospective because the Eyes corpus has
already been inspected. The three same-budget controls per frame globally
rename the symbols, preserving equality patterns, primers, isomorphs, and
absence of doubles. They do not support a significance estimate.

This is a negative result for the specified chart family and recovery test.
Four prose controls do not show that the search could recover feedback with
different inner-layer statistics. The test supplies no general exclusion of
reversible feedback, and no key or plaintext.

The independent audit streamed all 384 shortlisted candidates and checked
the score and edge counts in each stage as applicable, along with exact
planted decoding and the stored input and key hashes. It did not independently
repeat the native all-key search.
