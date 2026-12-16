# Repeat gaps impose seven schedulable passive moves on the Eyes

Under the 83-card swap-and-rotate model with D=33, right S=8,
K=41 and an unrestricted first head, only seven of the 474
repeat gaps in the Eyes force a passive move in the one-card
relaxation. All seven demands can use distinct steps, and each
assigned step can be avoided in some other feasible schedule.
Neither the scalar count nor the timing constraints contradict
the model.

| Dataset | Repeat gaps | Minimum moves summed over gaps | Forced steps |
|---|---:|---:|---:|
| N913 uniform | 476 | 4 | 0 |
| N913 biased | 483 | 3 | 0 |
| Eyes | 474 | 7 | 0 |

Between two successive emissions of the same card, its path gives
a minimum number of passive moves and the set of times at which
some legal path moves it. Matching assigns one distinct time per
required move. This supplements a scalar budget by checking local
competition for steps. It allows a schedule to combine times from
incompatible paths and omits obligations before a card's first
emission or after its last. The seven-move total therefore describes
these repeat gaps and does not estimate the physical number of
passive swaps. A feasible schedule leaves shared-deck compatibility
and plaintext unresolved.

The test used the N921 domains over all 1,036 cells in each dataset.
The two planted traces respected all projected demands and eligibility
sets. The producer agreed with exhaustive input enumeration on 400
small cases. The independent checker recomputed all 1,433 gap
projections using literal swaps and carried the union of eligible
times forward with the minimum cost. It verified each schedule and
exhaustively tested whether each assigned time was avoidable. Inputs,
source keys and code were hash recorded. All data were previously
exposed and coordinates remain raw, zero-based and header-inclusive.
