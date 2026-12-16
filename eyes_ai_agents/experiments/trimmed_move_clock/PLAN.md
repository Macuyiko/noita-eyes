# Head-inclusive windows and a one-permutation necessary condition

N236 rules out identical ordinary-deck moves for ALL L emissions of each
registered L-cell isomorph. It does NOT rule out interpreting the first cell
as an entry head and the remaining L-1 cells as common moves. This is explicitly
a NEW trimmed equal-selector hypothesis, not a repair counted as N236 success.

Model: N188 common83-card reset with unknown top u; first raw cell swaps to
top without reserve update; each body step emits/swaps one non-top physical
selector position, then applies the SAME arbitrary82-reserve permutation R.
No selector-count bound. Same selector words are ASSUMED at current full
positions E2[40:71]/E2[75:106], E4[58:90]/E5[59:91], and
E4[69:102]/W4[72:105]. These plaintext/move identities are not observations.

Token ownership x_u[p-1] is computed solely from output history and u (N188).
If q(x) is its initial reserve position, current position is R^(p-1)q(x).
For equal selectors at p and p+delta, x_B=H^delta(x_A), where
H=q^-1 R^-1 q. The three deltas are35,1,3. Thus every paired token gives a
weighted edge x->y of delta under ONE permutation H of all82 non-u labels.

Finite test: for each u0..82, form all96 edges. In each connected undirected
component assign integer potentials along edges. Let g be gcd of all closed-
walk residuals d(x)+delta-d(y). A possible common H cycle length L must be
1..82, divide g when g!=0, and give distinct residues d(v) mod L for every
distinct label in the component. No admissible L is an exact exclusion of u.
If every component has options, status UNKNOWN: do NOT claim a global
permutation exists, since components may require nontrivial cycle packing.
No SAT, search, optimization, hidden-state completion or cycle-type restriction.

Budget all83 heads/all96 fixed edges; global affine renaming uses same budget.
Inputs full1036 data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Zero-based/header-inclusive/half-open; t=fullpos-1. All target data/windows
previously exposed, no train/holdout/blind prediction claim. Pure model-conditional
necessary-condition audit. Failure excludes ONLY the model+trimmed move identities.

Before target: check32 fresh shape-matched physical plants (arbitrary C,R,30
physical selectors, same copied selector words at the exact trimmed coordinates).
True u/H must satisfy every edge and its component cycle length must remain
admissible. This is filter soundness, NOT unknown historical key recovery.
An abstract contradictory graph (0->1 weight1,1->0 weight1,0->0 weight3) must
exclude every finite cycle; a3-cycle fixture must pass. Independent small-n
permutation oracles must find no false exclusions. Global relabeling is expected
invariance, not a null or statistical evidence. No changed alignments after result.

Independent checker reconstructs ownership with a literal unrotated deck,
uses a separately implemented potential/gcd check, verifies all actual edges,
component length sets/certificates, physical plants and hash bindings. No old
framework; N188 small mechanics supply mathematical reference only. Do not resume
the shelved unknown-key native solver. Ledger afterward with exact scope.
