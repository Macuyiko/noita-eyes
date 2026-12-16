# The E4/W4 alignment alone contradicts the reversible ring-jump model

A checked UNSAT proof rules out satisfying all 33 trimmed
E4/W4 equalities (H3) with a single circular order. H1 and H2
were absent from that formula. This localizes the earlier
three-alignment conflict to H3 at the level of whole policies.
Which individual equalities within H3 are needed remains open.

| Active policies | Result |
|---|---|
| H1 | UNKNOWN at 45-second wall guard |
| H2 | Earlier N927 ring replayed independently; new search timed out |
| H1 and H2 | UNKNOWN at 45-second wall guard |
| H3 | Verified UNSAT |
| H1 and H3 | Verified UNSAT |
| H2 and H3 | Verified UNSAT |
| All three | Verified UNSAT in N930 |

The mechanism is unchanged. Remove the newest ciphertext symbol
from the common circle and advance from the older one by one of
82 possible jumps. H3 uses E4[69:102) and W4[72:105) as its aligned
outputs. The result is conditional on equality of those inputs
and the exact two-output state rule. The first tied outputs still
use one preceding ciphertext symbol outside their aligned windows.
Dropping that boundary equality, changing the state update, or
using different alignment premises lies outside this proof.

Each corrected formula includes only the selected aligned ties
and the proved residue bounds for those ties. The H3 orientation
gauge is used only when H3 is present. Each case ran in a distinct
Glucose4 proof-logging process under the same 45-second wall guard,
with up to six concurrent processes. The three H3-containing
negative runs took 10.291, 30.767, and 11.600 solver seconds.
Their three certificates passed DRAT-trim. Both known
control rings and the existing H2 witness passed pinned encoder
checks. The independent audit physically replayed the H2 witness
and checked all proof and formula hashes.

The first subset attempt exposed a faulty export. A large
bit-vector Distinct constraint left structured equalities when
exported, and three apparent SAT answers failed permutation
extraction. The corrected encoder uses explicit pairwise rank
disequalities before bit blasting and checks that every output
literal has an atomic Boolean variable. The invalid initial files
were retained, and the corrected formulas received the original
budget. The earlier N930 certificate used explicit pairwise
disequalities and is separate from the invalid first attempt.

All 1,036 cells were loaded, with raw0 external and raw[1:3) as
the two-symbol warmup. Coordinates are zero-based, header-inclusive
and half-open. All data were previously exposed. The result
does not identify the cipher or recover the plaintext.
