# Common conjugated affine maps: fixed partial-word falsifier

## Model

One unknown bijection q: {0,...,82} -> F_83 conjugates each of the three
registered partial relabelings to x -> a_r*x+b_r, with a_r nonzero. Each
relation has its own slope and intercept, but q is shared. Parameters are
83! possible labelings and three affine maps. All are reversible. There is
no asserted plaintext equality and no complete encryption model.

Use exactly the three representative windows of cyclic_relabeling/PROTOCOL.md:
E2[39:71]->E2[74:106], E4[57:90]->E5[58:91], and
E4[68:102]->W4[71:105]. No nested repetitions, seam expansion, or new window
selection. The entire data/corpus.json is loaded and validated (1,036 cells).
Record exact input, protocol, implementation, and certificate hashes.
Coordinates are zero-based, header-inclusive, half-open.

## Exact falsifier

Two different one-dimensional affine maps over a field agree on at most one
input. Therefore any two words in the common generators and their inverses
which agree on TWO distinct observed inputs must agree at every input where
both observed partial paths exist. A disagreement at a THIRD input is an exact
contradiction. This property survives arbitrary common relabeling q.

Enumerate the identity and all freely reduced words of lengths 1..4 in three
generators and their inverses: 937 words total. Apply a word only where every
edge is actually observed. The empty word is the mathematical identity; no
missing nonempty-word edge is filled with identity or any other value. Return
the first two-word / three-input certificate in deterministic enumeration
order. An independent checker must reconstruct and replay all six source paths.
No certificate within this budget means UNKNOWN, not compatibility or exclusion.

## Split, calibration, controls, and stop

Use the same retrospective first-two-thirds training split as the cyclic test.
Run the identical word budget separately on training and full windows. This is
an algebraic falsifier, not a key-fitting algorithm: neither a pass nor a late
contradiction constitutes a frozen plaintext/ciphertext prediction. Every
window and the whole corpus were already inspected before this test.

- Exhaustive independent conjugacy oracle over p=5: 32 planted affine and 32
  arbitrary partial-bijection cases; every exclusion must agree with exhaustive
  infeasibility. UNKNOWN is permitted.
- 16 dense planted common-affine instances must not be excluded. Then swap
  two outputs of one otherwise identical generator: recover and independently
  replay a contradiction certificate for each such non-affine plant. This is
  recovery of planted violations, NOT recovery of hidden numeric keys.
- 16 full-length planted corpora with the same selected window lengths and
  overlaps; known affine keys must replay and no false certificate is permitted.
- One global random label permutation must preserve the real status.
- 32 per-panel permutations, fixing every symbol in E1[1:25] plus 66 and 5,
  exactly as in the cyclic experiment: preserve within-panel repeats, adjacency,
  selected isomorphs, overlapping dependencies and literal common openings.
  Other cross-panel literal matches are not all preserved. Apply the identical
  937-word search and split. These are limited specificity controls, not a
  p-value or a positive discovery test; there is no refitted window selection.

Stop after these fixed checks; do not extend word length or change windows in
response to the result. An exclusion names only a common conjugated AGL(1,83)
action on these constant-window relations. Do not exclude arbitrary permutation
groups, dynamic alphabets, other fields/representations, or actual ciphers not
implying these constraints. Record results and limitations in ledger.csv.

Motivation: the checked common-83-cycle contradiction motivates a broader
algebraic test. Ledger H01 and the historical inventory's section B identify
invalid older conjugacy/power shortcuts; this test never closes an open path
or invents map entries.
