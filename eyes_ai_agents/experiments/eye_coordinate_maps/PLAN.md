# Can the three registered local maps act independently on the eyes?

Model hypothesis, separately for each of the three primary registered raw
isomorph windows: decode v as (v//25,(v//5)%5,v%5). A fixed permutation of
the three coordinates followed by an independent bijection of 0..4 in each
coordinate maps every source triple to its aligned destination triple. This
contains rotations/reflections of directions and is more permissive: arbitrary
direction relabelling, even moving the centred-eye label, is allowed. No
plaintext equality, alphabet or language is assumed. This tests the observed
local maps themselves, not a full cipher mechanism. Different triangle
partitioning and position-dependent actions are outside scope.

Necessary invariant: Hamming distance between every pair of source triples
equals distance between the corresponding destination triples. A single
violation excludes the model for that window. Preservation is UNKNOWN, not
a proof of extendibility. Budget all unordered position pairs in exactly
E2[39:71]~E2[74:106], E4[57:90]~E5[58:91], E4[68:102]~W4[71:105].
Record first lexicographic violation and full violation count; no selecting
new windows or weakening transformations after evaluation.

All1036 cells loaded from sole data/corpus.json, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates raw zero-based header-inclusive half-open. All targets previously
exposed; exact retrospective necessary-condition test with no fitting or
holdout forecast. No p-value or statistical null.

Before target: on a clearly separate synthetic complete125-triple grid, apply
all6 coordinate permutations with deterministic nontrivial per-coordinate
digit bijections; verify allpair distances preserved. A damaged synthetic
mapping (duplicate one output) must fail. These are mechanics controls,
not alternative ciphertext or unknown-key recovery. Independent checker
will use fixed-width base5 strings rather than integer digit decomposition
and check every recorded pair/witness plus code/input/result hashes.
