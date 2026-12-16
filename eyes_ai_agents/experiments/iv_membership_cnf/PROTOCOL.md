# N189: joint unknown-top membership CNF with conserved cardinalities

Frozen before computation. Encoding/supplied-key validation ONLY; no native
solver or target feasibility search in this record. N188 semantics audit is
prerequisite. A subsequent runtime/source decision protocol must precede any
actual fit. Preserve N50 failed recovery; correct CNF is not recovery.

Model N188 IV/common83reset/arbitrary82reserve permutation/non-top body
emit-swap-update/shared support<=30/all cycle partitions. Joint encoding on
n=83 labels includes inactive dummy at unknown initial top u: permutation
G(u)=u and u notin A. Remove dummy to recover N188 exactly. One-hot Z selects
u; P[x,y] one-hot rows AND columns specifies G. M[t,x]=1[G^t(x)in A].
Condition every observed body token x at t on Z[u]. IV ownership must be
derived separately for each candidate u, including identity IV cases.

Variables fixed order: row-major P n^2; row-major M (T+1)*n; Z n; then
threshold D[t,i,k] for t=0..T,i=1..n,k=1..min(cap+1,i). D counts at least k
ones among first i M[t] variables. D[t,0,0]=D[t,i,0]=TRUE; k>i FALSE.
For y=D[t,i,k], a=D[t,i-1,k], b=M[t,i-1], c=D[t,i-1,k-1], encode
y <-> a OR (b AND c) with clauses(-a,y),(-b,-c,y),(-y,a,b),(-y,a,c).
Simplify Boolean constants, repeated literals and tautologies, preserve order.
Forbid D[t,n,cap+1] when cap<n. Also equate D[t,n,k] with D[0,n,k] for every
t>0,k1..min(cap,n). These entailed links propagate conserved cardinalities;
they change no model. No strict cardinality30 assumption: support may be0..30.

Clause order: P rows then columns exact-one(pairwise); Z exact-one; each u
dummy implications; recurrence for t,x,y two conditional equivalence clauses;
each time-layer threshold definition/bound; cross-time final-threshold links;
conditional observed units in u/panel/body order, duplicates retained.
No proof of general machine-code equivalence or native UNSAT is claimed.

Preflight: degree2,T2,cap0..2, all4096 P/M/Z primary assignments with
deterministic threshold extension, compare CNF against independent semantic
definition. Additional64 seeded189900 random n3,T3,cap0..3 assignments.
Threshold equivalences must determine auxiliaries uniquely; independently
check all truth-table cases of the four-clause local gate and at least128
seeded standalone counter input vectors. Retain witnesses/digests.

Full supplied-key fixtures: fresh189001/189002 arbitrary-reserve IV sources
at original nine lengths, random deck/R/30selectors/randomIV/iidchoices;
global189101/189102. Same unconditioned generator policy as N188. Derive a
complete joint P/M/Z/threshold assignment from supplied u/G/A and verify
EVERY streaming clause and exact digest, not sampled clauses. These four
views are two related source pairs, not independent language samples or
blind decision recovery. No search receives truth because no search runs.

Sole corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276;
load1036 cells, future679 constraints full[1:floor(2*n/3)), t=fullpos-1,
zero-based/header-inclusive/half-open.348 suffix not fitted. Actual previously
exposed. Only geometry (n83,T89,cap30) is computed; no actual target CNF/fit.

Independent checker imports no producer/encoder/codec, reconstructs source
RNG/physical outputs/token ownership and scalar membership/thresholds, derives
clauses independently and checks every digest/variable count/supplied truth.
Reject malformed permutation, active dummy, damaged membership, wrong
threshold and omitted/reordered clause receipts. No comparative target/control
score, p-value or model exclusion from this encoding validation.
