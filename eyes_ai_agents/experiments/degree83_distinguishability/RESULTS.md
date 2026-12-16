# Bounded83-position distinguishability check: UNKNOWN, no stronger degree bound

This targets the finite83-position requirement left open by N320, without a
key solver or new source selection. Test only its two unexcluded frozen source
assignments: actual printable and control letters. These use different source
profiles and cannot be treated as matched statistical replications. No new
quotation, alphabet cap, shared reset or distinct-head assumption is introduced.

For each panel, absorb the first plaintext operation into its arbitrary initial
frame Q_m=D0_m P_p0. Body output0 observes root0. For output t>0, traverse signed
word(-p_t,...,-p_1) with T_a=P_a^-1: its endpoint is P_p1...P_pt(0). This is a
gauge conversion, not dropping the first input from the message. Equal observed
outputs within a panel force equal endpoints; unequal outputs force unequal
endpoints. No raw label/state identification is imposed across independent IVs.

The shared signed-prefix trie has inverse edges. Fold all forced equalities
from within-panel observations and deterministic/injective action. A pair of
states known different remains different after any common defined signed
transition. Record an observed source witness or a prior-pair+letter proof for
each propagated inequality.84pairwise unequal states would rule out83positions.
Graph vertex count alone is never a lower bound: unproved identifications remain
possible, as the known83point calibration illustrates.

Results under the fixed budgets:

| Frozen case | Trie vertices | Folded vertices | Proven inequality pairs | Greedy clique | Status |
|---|---:|---:|---:|---:|---|
| control letters |56309|35527|500000|67|UNKNOWN|
| actual printable |56063|35216|500000|68|UNKNOWN|

Both inequality closures hit the500000pair cap; neither is complete. Each greedy
clique check ran its128degree-ordered starts and found no84certificate. These
are verified cliques, not maximum-clique claims. Both raw cases already have a
panel with68distinct observed outputs, so the known basic lower bound is68
before this test. The new target clique only matches that bound, and the
control's67greedy result is weaker than it. No stronger lower bound,83point
realization, complete key, source identity or plaintext is obtained. The result
does not exclude the remaining source assignment. No budget increase follows.

Before actual evaluation, known N318operations with nine independent IVs give
physical coordinates for every calibration trie node. The checker independently
verifies those coordinates, the absorbed initial frames, every equality and all
proven inequalities against83actual positions.612small n3/n4permutation actions
check inequality propagation; producer complete83/84inequality graphs exercise
clique recovery. These are mechanics controls, not blind key recovery. The known
fixture never gives a clique exceeding83, even though its symbolic graph can be
much larger. No cardinality inference is made from symbolic graph size.

An independent checker reconstructs signed prefixes using explicit word tuples,
validates the initial source endpoint equations, replays every fold certificate
with a separateDSU, checks every final signed edge, and validates ALL500000
inequality proofs per case. Each observed base pair and each derived pair is
checked, as is every edge of the reported clique. It verifies the known physical
action and exact input/source/prior/key/plan/code hashes. It does not certify
closure completeness or maximum clique when the capped heuristic cannot do so.
All checks pass. Producer counters/timings are not independent evidence counts.

Budgets per case:100000trie vertices/1000fold passes/60second build;
500000inequalities/60second closure;128greedy starts/30seconds, stop84. Initial
vertex/fold and clique budgets finish; the inequality cap is the active limit.
No arbitrary quotient-state search, fitted key, source reselection or expanded
budget was run. Raw/source/control data and all source hypotheses were exposed
beforehand; no holdout or statistical significance is claimed.

Full1036sole data/corpus.json loaded unchanged;9h1bodies total1027. Body output t
is raw t+1, raw coordinates zero-based/header-inclusive/half-open. Trie letters
are signed character IDs, not raw numeric symbols. Source p0is in the absorbed
frame explicitly. All saved source hypotheses remain hypotheses; failure to
find84is not compatibility or evidence that the cipher uses this ordinary model.

Decision: close this particular degree-bound attempt at the frozen cap. It has
not advanced decryption beyond the pre-existing68state observation. Reopening
needs independently identifying key/construction evidence or a substantively
different exact degree constraint, not additional clique starts/pair budget.
Reproduce run.py then check.py with uv Python-Xutf8-B. result.json contains the
full fold/inequality/clique certificates; check.json binds their independent
audit and exact input/fixture-key/code hashes. The goal remains unsolved.
