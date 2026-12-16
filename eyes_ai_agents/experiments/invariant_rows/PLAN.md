# Invariant equal-size rows with row-dependent moves

Test whether registered and Caboose maps jointly extend to
permutations preserving one shared partition of 84 cells.
For each nontrivial divisor b of 84, a row has b cells and a
map may independently permute the cells of each row after
sending the row to another row. Assign all 83 corpus labels
and one dummy to the 84 cells. Any returned row assignment
and row permutations must admit a literal full completion.

Use each Caboose alignment separately, with all four
registered maps, and dropping either E4/E5 overlap in
separate sensitivity cases. Reuse the previous same-row
closure as sound pruning. Iteratively remove vertices with
fewer than b-1 possible row mates from the compatibility
graph. If this empties a label's domain, record a certificate.
Reuse the earlier eight-label certificate for the full
and drop cases with at most seven rows. Remaining cases get
one deterministic 8-second CP-SAT run each. UNKNOWN remains
open. Independently verify graph certificates and completions.

Use a fresh positive control with arbitrary different
within-row permutations on each move. Also test a single
83-cycle on 84 cells as a negative control. The full corpus
and maps were previously exposed. No holdout and no claim
that the ciphertext isomorphs are plaintext equality.
