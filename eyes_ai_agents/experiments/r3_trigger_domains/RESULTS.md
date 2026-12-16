# Unknown starting deck for five compact R3 triggers

Each body starts from the same arbitrary deck of 83 distinct labels. A move reads head h in [0,K), emits its label, then rotates the deck by stride s if h is nonzero and applies a fixed trigger permutation G if h is zero. Tested the five additional triggers from N1050. All 1,027 body symbols were used. Headers external. No plaintext equalities or language constraints. All nine panels had prior exposure.

For each family and nonzero stride, test the largest contiguous window that guarantees no doubles. Every narrower window has a subset of the available input sequences. Width equals min(s,84-s,G^-1(0)); directly checking all normal heads and the trigger verifies each boundary. This gives 409 positive-width cases. At each tick, propagate possible slots for all 83 labels under the two possible updates, restricting the trigger branch to a zero head. Intersect domains at the common reset and enforce uniqueness of singleton slots. Contradictions are final; a case reaching 28 passes is unresolved. A reversed traversal reproduces all single-step statuses.

| Trigger | Maximum-window cases excluded | Minimum width surviving single-step filter | Width 27 survivors | Width 37 survivors |
|---|---:|---:|---:|---:|
| Rotation then reverse first 27 | 69 / 81 | 23 | 4 | 5 |
| Reverse last 56 then rotation | 39 / 82 | 14 | 20 | 10 |
| Faro then rotation | 38 / 82 | 5 | 30 | 10 |
| Mongean instead of rotation | 28 / 82 | 6 | 31 | 11 |
| Inversion then rotation | 23 / 82 | 6 | 30 | 10 |

Permutations are expressed on deck indices, so the operation descriptions above refer to physical deck updates. The width columns use the single-step filter consistently. We rechecked every computed frontier on both sides when legal. Enforcing all four trigger patterns across two consecutive ticks adds one exclusion (tail reversal, stride 62, width 21). An independent literal position implementation verifies this extra contradiction. Splitting the first body label 66 over all initial read slots did not close any further maximum-window case. Twenty full-length known-key controls, four per trigger, pass both filters. No recovery is attempted on the plant or implied for the unknown target cases. Input and result hashes are pinned. Coordinates zero-based header-inclusive half-open. No automatic conclusion about untested triggers, per-panel decks, or inputs that avoid doubles incidentally.
