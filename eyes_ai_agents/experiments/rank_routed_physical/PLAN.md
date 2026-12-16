# N659: exact physical rank-routing feasibility

Model is N658 phase0 (cross on odd zero-based rank), retained start0 only:
input(b,r) emits the selected card and inserts it at the front of b XOR(r mod2).
All83 cards are unique. Initial membership is common, initial within-pile orders
may differ independently by panel. Valid ranks0..82; at most37 distinct(b,r)
inputs globally. No language, numerical eye-key relation, crib, unknown update
table or additional movement is supplied. Initial card0 is in bank0 as a safe
global bank-name gauge. Other phases/framings/common initial order are untested.

Assume only offsets1 onward of the three primary words:
E2[39:71)~E2[74:106), E4[57:90)~E5[58:91),
E4[68:102)~W4[71:105). Raw zero-based/header-inclusive/half-open. The word
equalities,37 cap and reset policy are hypotheses, not ciphertext observations.

Repeat ranks are exact recency counts of same-bank cards. A first appearance
has rank equal to the number of resident previously emitted cards plus its
rank among the still-unemitted initial cards in that bank. The latter is bounded
from0 to remaining count-1. Those bounds are sufficient for arbitrary per-panel
initial orders: reconstruct by reverse-inserting first appearances at these
relative ranks into the final unobserved-card lists. Physically replay every
returned key/input sequence. This is a complete model under per-panel orders,
not merely N658's parity relaxation. Common initial order is not asserted.

Calibration before target: eight tiny cases, including exact negative controls,
must match exhaustive partition/order enumeration. Exhaustively verify reverse
first-appearance reconstruction on every three-step trace on3/4 cards and all
two-pile orders/splits. One fresh target-shaped source uses frozen N658 source
generator phase0/start0/index4 (seed658004), not previously fit or inspected,
with the same word dependencies and at most16 planted inputs. No source-key
hint, bank trace or planted alphabet is supplied to fitting.

This gate tests physical FEASIBILITY, not original-key/meaning recovery: the
first control key must satisfy all1036 cells, exact ranks, all word ties and
37 cap, with independently reconstructed/replayed orders. A different key does
not count as original-key recovery. No reserve truth selects the key. Everything
is fit; all target data were previously exposed. No predictive or decryption
claim can follow from this feasibility test alone.

Budget:600 nominal total seconds per large dataset,16 workers, seed659, first
solution only, no hints and no retries. Model building counts against budget;
native shutdown overrun is logged. Same configuration for source and target.
UNKNOWN or failed source stops target admission. INFEASIBLE is a scoped native
result until independently certified; never a general family exclusion. A SAT
target supplies only a frozen compatibility witness with full independent replay.

Record exact corpus/source/input/key/plan/encoder/model hashes, timing/status,
support, all reconstruction checks and a concise ledger entry. Do not change
cap/reset/word policy or select another key after evaluation.
