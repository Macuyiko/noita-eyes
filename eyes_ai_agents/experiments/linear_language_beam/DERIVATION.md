# N55 — exact affine pruning inside a source-free language search

The cipher remains a hypothesis: q is an83permutation, q0=0,q1=1;
s assigns each English letter a distinct nonzero increment. Every ordinary
cell satisfies q(current)=q(previous)+s(letter)mod83; reset previousRAW0at each
panel. The gauge removes simultaneous translation/scaling, not plaintext words.

## Symbolic state

Represent each knownq-coordinate and each letter increment as a26variable
affine form F(z)=sum_j F_j*z_j+F_const over GF83. Initially s(letter j)=z_j,
q0=0,q1=1. Unknown raw labels do NOT receive made-up coordinates.

For a guessed letter l:

- At a previously unseen current raw label, define its form as
  Q_current=Q_previous+S_l.
- Otherwise require R=Q_current-Q_previous-S_l=0.
- If R has no variable coefficient but a nonzero constant, reject exactly.
- Otherwise normalize the lowest nonzero coefficient to1and replace every
  form F by F-F[pivot]*R. This eliminates one free variable while preserving
  the full affine solution set for the accumulated equations.

Reject a state when two knownqforms are IDENTICAL, an increment form is
identically0, or two increment forms are identical. Every assignment would then
violate a required permutation/nonzero/injective condition. Hashes only speed
comparison; a matching hash is confirmed by exact vector equality.

The converse is NOT valid: several nonzero/disequality conditions over a finite
field can jointly be impossible without one individually forced collision.
Thus a remaining free affine state is necessary-only UNKNOWN, not a key.

For independent verification, substitute guessed letters into the original
107variable equations (81unfixedqvalues +26increments). Reverse-column
Gauss-Jordan yields independently determined coordinates and affine consistency;
this does not reuse the native state's26variable elimination.

## Search and limitation

Language search tests all26next letters for every parent, then retains only
256necessary survivors by accumulated frozen language score and fixed ties.
Exact rejection of ONEguessed prefix is not exclusion of the cipher. A correct
prefix can be discarded for ranking alone long before enough constraints fix
the wheel. Once it is gone, later equations cannot recover it without a new
search, which this experiment does not authorize.

In all eight new plants, the true key remains a valid witness for the true
prefix, but that prefix is absent after3or4steps. Independent post-selection
scoring shows its next-letter score below the retained cutoff. The remaining
frontier becomes empty after79–91processed training cells, far short of688.
No full key/plaintext is returned, and no suffix is evaluated.

These depth numbers are COUNTS of scheduled plaintext cells: depthdmeans the
first dtraining events, not a zero-based corpus position. At depths3/4the
affected true prefixes are E1[0:3)orE1[0:4), header-inclusive. No header role
or language property of the actual Noita corpus is inferred.

The result identifies a limitation of this frozen source-free beam, not a
repair of N53/N54or a reason to enlarge width/change scoring/order after seeing
the outcome. Known-source success does not imply blind-language recovery.
