# Exact four-selection predicate, without a new key search

Same80-command nine-card stable-extraction rule; no new cipher hypotheses.
Given four preceding selected card triples and one current target triple,
ask whether ANY incoming head order makes the final input allowed. Earlier
four steps are allowed without legality checks: this is a necessary local
relaxation of a physical history, never a sufficient full key test.

Exact reduction: each card's last4 membership bits form its score, newest
bit highest. The final head must be ordered by non-increasing score;
equal-score cards can appear in any order. Encode one-hot final card order,
score-bit links, adjacent score comparison and current selection bits.
Current3 selected positions must avoid012/013/034/345. Initial card orders
are thus eliminated, not guessed. Input-cardinality3 constraints can be
omitted only when already guaranteed by a global triple chart.

Falsifier: any disagreement with complete five-card/two-selection oracle,
or rejection of a true physical window, invalidates this kernel. Check all
10^3 windows at n5,L2 using all120 initial heads; test all2000 length5 windows
from the two given N718 true layouts at n9,L4; prove the fixed N766 negative
instance UNSAT with a saved Glucose4 proof and the existing C DRAT checker.
No timing/UNSAT exclusion about an unknown actual key is claimed.

Coverage screen: fixed L4, every length5 token-address window of ALL54 saved
N767 rejected charts (actual22/source1=32), no selection/refit. Report how
many charts are rejected using only active addresses, and how many when all
addresses are used. Previous rejected charts are a dependent diagnostic set,
not fresh controls, predictive validation or statistical evidence. True given
charts are soundness positives, not blind recovery. Same exact local predicate
and window enumeration in every case. No L increase after seeing coverage.

Budget180seconds total; no native unknown-key search, no longer N767 run.
Recovery check is only a local admissible head witness for SAT windows.
All1036 actual cells loaded, all data previously exposed, no holdout. Every
input/model/proof/code hash saved. Independent checker uses stable ordered
blocks/explicit physical heads, not the producer's score-sorting CNF.
Positions zero-based/header-inclusive/half-open; local window ends are named.
