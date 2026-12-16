# N895: forced common opening before wraparound

Frozen2026-11-17 before finite enumeration. Last N894 was progress:
source894000 exactkey/1036heads recovered120.121172s, actual83D36S1K37
nativeUNSAT67.432030s, independentauditPASS. No formal general exclusion.
Ledger inventory N874/N875/N889 covers common second/third-majority and
nested cores, but no opening-horizon statement. No old run is invalidated.

Model: unique labelled deck of size n, common root before distinct ordinary
first inputs in R=0..K-1; emit A[h], swap h,h+D, rotate rightS.
Integers D>=0,S>0,K>=2 and K<=D+S<=n-K WITHOUT modular wrap. These are
hypotheses; no PT/crib/language or arbitrary isomorph equality policy.
Let T=ceil((n-D-K+1)/S). Raw t is zero-based/header-inclusive.

Primary claim, from N894's untested note: a following common CT prefix
avoiding the group's first CT labels has ALL its heads equal through
raw[1:T). Each shared label there is not at any initial partner slot a+D.
Secondary, separately frozen strengthening: the header-label exclusion
is unnecessary for head equality. For D>0, no common label in that horizon
can actually have been touched by either first swap, including active
header labels. Report both, including any counterexample; no retrospective
change of scope to turn a failed strengthening into success.

Proof route: after two distinct first swaps, a changed card occupies
two unrotated locations separated by D, except active/passive overlap
separated by2D. In the D case, a first passive capture of the upper copy
would put the lower copy at the common active head, contradicting a common
output. If the lower copy is captured first, the upper copy after rotation
is >=2D+S>=D+K, beyond the whole partner zone until wraparound. In the2D
case its upper copy is already >=2D+S>=D+K after the first step. Until
raw T no upper position can wrap, since <=K-1+D+tS<n. It stays >=D+S>=K,
so the changed card cannot be a shared output. Untouched cards at equal
positions stay equal under common preceding head updates. D0 is identity
swap: heads equal throughout, but touched-card avoidance is not asserted.
Pairs suffice for arbitrary groups by applying the same result to each pair.
Prove label-renaming equivariance explicitly; identity-root finite cases
then represent arbitrary roots under global output renaming, not n! brute.

Falsifier: ANY physical shared-prefix counterexample in the stated horizon,
or independent stationary replay/trace/count discrepancy. Enumerate ALL
n=5,7,9,11; K=2..floor(n/2); all nonwrappedD/S satisfying the inequalities;
all distinct first-head pairs; every following common-CT continuation
through the ENTIRE horizon T-1, including repeated and header labels.
No hidden depth cap or discarded branch. One identity root, plus a reverse
labelled-root equivariance check of the complete traces. Each producer/
independent auditor45s guard; failure is incomplete, not theorem proof.

Controls: first N875full83 opening witness with a genuine third-head
outlier (D33S8K37,T2) refutes extending the safe horizon by one in general.
Different-root n7D2S1K3 control keeps ordinary first inputs/distinctheaders/
nonheader shared secondCT but has different secondheads, isolating common
root. No native SAT fit in this experiment; explicit source roots/words and
trace hashes for controls. The general argument is proof, finite checks
validation, not exhaustive83-card key enumeration.

Actual evaluation: load FULL data/corpus.json only,1036 symbols, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
At the next UNRUN front37/delta37 setting D35S2, extract all pairwise shared
prefix head equalities and first-swap endpoint exclusions in the claimed
safe horizon. This is symbolic deduction conditional on the model, NOT
actual physical key fitting or an established PT alignment. All data exposed;
no language, prediction/holdout/statistical null/pvalue. Endpoint exclusions
must flag any header return contradicting their premise. No actual exclusion
unless an explicit contradiction is found and independently verified.

After audit add concise ledger entry, byte-preserve history and update only
ledger manifest hash; run python -B verify.py. No native rerun/parameter scan,
no N894 UNSAT treated as proof of this theorem or all37 models.
