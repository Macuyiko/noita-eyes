# Exact withheld-eye predictions on the constant-offset band

Every tested withheld Eyes value has **67 to 75 possible labels**,
with a mean of 71. The true label survives in all 18 tests. A dense
planted band yields 17 correct singleton predictions out of 18.
The same fitting rule can be predictive when the copies share enough
observed labels across roles.

The target is the constant-offset band suggested by N1073 in the
four N1056 aligned copies. The nine columns come from W1[40:49),
W1[70:79), E2[45:54), and E2[80:89). Assume a shared latent chart
q assigning every raw label a distinct coordinate in GF(83).
Within the band, each non-base role has a fixed chart offset from the
base role. The offsets are distinct and nonzero since all four eyes
differ in every column. This is a conditional test of the selected
band and does not infer equal plaintext. The corpus, the alignment,
and the proposed band were previously examined.

For each of the six distinct W1 base eyes, mask one target role
wherever that base eye occurs, then test all possible target labels.
Normalize the first nonzero shift to 1 and consider all 6,480 ordered
pairs for the other shifts. The training edges give each connected
component relative coordinates. Cycle inconsistency or an internal
coordinate collision rules out an assignment. Otherwise, an exact
placement search checks whether disjoint translates of the components
fit in the field. The unused coordinates can be bijected to the
remaining labels. Since unseen raw labels can be freely renamed, one
representative checks the whole unseen class. No search capped.

| Case | Unique correct | True label allowed | Allowed labels per fold |
|---|---:|---:|---:|
| Eyes | 0/18 | 18/18 | 67–75 |
| Global relabel of Eyes band | 0/18 | 18/18 | 67–75 |
| Dense planted band | 17/18 | 18/18 | 1 or 75 |
| Dispersed planted band | 0/18 | 18/18 | 75 |

Sixteen of the 18 withheld Eyes outputs lose their only occurrence
in the training equations on that fold. The other two both hide
label 13, at E2[46] and W1[74]. Even there, the model allows 75
labels, including 14 labels known in each training fold. The choice
to mask by base eye prevents an identical repeat from revealing the
answer. The dense and dispersed controls each have six distinct base
eyes and the same duplicate placement, but deliberately differ in
the amount of chart overlap. They diagnose how overlap affects
recovery, with no statistical claim about the Eyes.

The independent audit replays 1,407 representative candidate tests
using numeric traversal and a separate component placement routine.
For every rejection it checks every normalized offset that survives
numeric traversal. It verifies the two control charts and checks the
entire predicted sets after global relabeling. The sole target is
`data/corpus.json`, loaded in full. Coordinates are zero-based,
header-inclusive and half-open. Result and receipt pin the input and
code hashes.

This result leaves the fixed-offset model compatible. The band alone
has too little leverage to freeze its chart or predict individual
eyes. Additional constraints would have to link chart positions
beyond this selected band.
