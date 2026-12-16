# Quadratic two-symbol feedback and bigram key recovery

The recovery check passed on two of three planted controls. On the remaining
homophonic control, a wrong key beat the planted key by one collision pair in
training. The gate stopped the search before scoring the Eyes. Target
compatibility remains unresolved.

The two preceding ciphertext chart values are x and y. The next chart value
is r*x + a*y² + b*y + p modulo 83, where p is the current inner code. With
nonzero r, the previous state is recoverable given p and the new state.
The chart is numeric or a shifted reciprocal, with its pole mapped to zero.
The grid has 84 × 82 × 83² = 47,451,432 key descriptions per control.
Affine changes of chart output only change the coefficients and globally
rename the decoded codes, so the score is invariant under those changes.

The score counts pairs of equal decoded bigrams arising from distinct
ciphertext quads. It counts a ciphertext prefix once across panels and weights
distinct quads by their remaining occurrence multiplicities. A decoded bigram
equality gives two linear equations in r, a, b. The search ranks keys on
the first seven panels, then uses the winning key unchanged on the last two.

The controls use the full 1,036-cell corpus shape and independent ciphertext
primers. The inner codes come from sampled English prose using a 27-code
alphabet or 83 randomly selected homophones allocated by frequency. The
gate required the unique first-ranked key to equal the planted key and
recover all 230 reserved codes on each control. The intended target split was
retrospective. Header-inclusive positions are zero-based, and each frame
would have retained two ciphertext primers.

| Control | Planted training score | Winning training score | Exact reserved recovery |
|---|---:|---:|---|
| 110500, 27 codes | 3706 | 3706 | 230/230 |
| 110501, 83 homophones | 93 | 94 | Failed |
| 110502, 83 homophones | 107 | 107 | 230/230 |

On control 110501, the planted key had six reserved collision pairs and the
training winner had two. The reserve was used to measure the frozen winner's
performance. The ranking rule was left in place.

The independent Python audit replayed all three plants, recalculated 2,016
retained candidate training scores from decoded streams, and checked the
reserved scores of all 24 finalists. It did not independently repeat the
native all-key enumeration. The input and producer hashes are in
`result.json`, and the audit receipt is in `audit.json`.
