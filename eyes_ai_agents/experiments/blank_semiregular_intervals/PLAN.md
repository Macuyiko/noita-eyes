# Short regular-head trajectory obstructions and direct-equality error clauses

Same regular blank-translation construction/common initial tile chart as N632:
each input right-multiplies the blank coordinate by a fixed group element.
An equal input word has a constant relative LEFT translation between its two
blank trajectories. Such a map is semiregular: every cycle has the same length,
the order of that element. This is stronger than an arbitrary permutation.

Sole actual corpus all1036cells, raw offsets0/1/2 separately. Use the same three
trimmed word hypotheses E2[40:71)=[75:106),E4[58:90)=E5[59:91),
E4[69:102)=W4[72:105). For each enumerate every aligned nonempty contiguous
subinterval (1585/window-set/frame;4755actual total). Rebuild before/after blank
initial-slot tokens from ciphertext. No new PT ties: a whole-word hypothesis
implies each of its subwords. These remain hypotheses, not observations.

Look only for exact partial-map defects: nonfunction/noninjectivity; two closed
cycles of different lengths; a closed cycle length not dividing84; or a closed
kcycle plus an injective path of>=k edges. Those preclude a uniform-cycle
permutation. Absence of these simple defects is not proof of a valid chart/key.
Fixedpoint plus movededge is the k1 special case. Record explicit token-edge
occurrences and raw cells; all checks finite, no solver or parameter fitting.

Each bad aligned interval yields a clause: at least one of its direct PT-cell
equalities must be false in this model. For each original word/frame compute
the minimum interval-hitting set, with equally sized disjoint bad-interval
packing certificate. This is an exact error lower bound for these clauses,
not the minimum errors for the full cipher. Direct assertions in separate
word families are distinct; summing counts them, not independent observations.

Apply exactly the same interval analysis to the three fresh N842 C84 controls
and verify every transported edge against its generating constant translation;
no false obstruction. Independent auditor reconstructs token traces using
literal swaps, every obstruction and interval cover/packing. Also enumerate
all partial injective maps on n3..6 to validate defect soundness where feasible:
use every uniform-cycle permutation and arbitrary restrictions as positives, plus all partial
maps n<=4 for full uniform-cycle-extension negative check. No statistical claims.
The matrices/old reports stay unchanged. Record hashes, zero-based/raw inclusive
headers/half-open intervals; comparison uses payload index=raw-offset.
