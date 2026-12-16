# N159: fresh joint support/order/phase recovery gate

Frozen before new source generation or fitting. Hypothesis/model unchanged from
N134/N153: c_m[t]=C[(p_m[t]+beta_m+t)%83], q=C^-1 arbitrary permutation,
shared arbitrary support S of size<=37, q[0]=beta[0]=0. First symbol ordinary,
no header removal/reset, no letters/crib/equality groups. N155 excludes only a
different hard support-only no-double construction, not this output-controlled
source. New method incorporates N154's exact one-support-exchange plus whole-q
assignment into iterative q/one-phase joint descent. Not extra N153 iterations
at its unchanged neighborhoods. No authoring mechanism or language established.

Fresh known-answer sources: seeds159001..159004, K26/37/26/37, N153 exact
generator (uniform random permutation and support; source codes drawn uniformly
from support except choices repeating the previous output). No conditioning on
coverage/recovery/retries. Four conjugates via159100..159103 and same generator
transport: equivalent relabellings, NOT independent statistical negatives.
All8 full1036 sources generated before any fit. Shapes exclusively from full
data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Prefixes [0:floor(2*n/3)) total688 only in worker inputs; suffix348, truth keys,
support and source seeds withheld from fitting. Fresh keys and draws, same
previously inspected model and target shape; no untouched actual-data holdout.

Budget each fit: allK1..37,2random starts/K,4cycles. RNGfitseed159. Each cycle:
for m1..8 enumerate ALL83phase values with exact whole-q assignment at fixedS
and otherbeta, choose minimum preferring current phase then smallest; preserve
current q if already optimal. Then topK histogram support at fixedq/beta,
ties prefer current membership then numeric. After eight panels enumerate
baseline S and ALL K*(83-K) remove-one/add-one supports at fixedbeta, exact
whole-q assignment each; choose minimum, baseline preferred on ties then
ascending removed/added values. Apply chosen S and q together. Same2starts and
4cycles even if no change. 523032 assignments/fit (196544phase+326488exchange),
2368phase blocks,2368topK blocks,296exchange blocks. At most600seconds checked
between blocks; timeouts UNKNOWN/no restart. Best observed prefix key chosen by
(errors,K,q,beta,S); no suffix selection. No parameters changed after evaluation.

Preflight 16 tiny n5 examples compare every proposed phase/support assignment
and its candidate minimum against exhaustive permutations. Independent checker
reconstructs source RNG by physical rotating wheels, all688/348 coordinates,
saved initial states and chosen intermediate costs, scalar support histograms,
monotonicity and global saved-key selection. Independently certified assignment
duals for all chosen phase/exchange q blocks (not every candidate/native call).
Three altered actual key/cost/input artifacts must fail. Hash exact inputs,
truth keys, engine, helper, code and selected keys. No unproved global optimum.

Run first original AND conjugate to completion, then independently freeze and
evaluate keys. Gate both exact q,beta,S and all348 suffix codes; if either fails,
remaining6 UNRUN and actualfits0. If both pass, continue other three pairs under
same rule. No actual fit in this protocol even if all pass: freeze separate
actual evaluation/controls only afterward. A failed gate falsifies adequacy of
this finite solver, not the progressive cipher family. Report known true prefix
cost0 as missed compatible solution if relevant, not uniqueness or key meaning.
Corpus positions zero-based/header-inclusive/half-open; no historical notes or
old executable dependencies. Ledger afterward; python -B verify.py before claims.
