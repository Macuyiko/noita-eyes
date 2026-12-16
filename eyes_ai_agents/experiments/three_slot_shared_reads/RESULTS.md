# Same reads on different decks at both E1/W1 returns

A common reset before raw 1 and the fixed N1005 chart replay 52 body
symbols in each of E1, W1 and E2 while satisfying all 17 same-operation
constraints in E1/W1 raw [29:33) and [37:50). The starting deck fits the
24-operation opening retained from N1203. In this witness the two decks
share 65 of 83 slots before raw 29 and 61 before raw 37. Their full
states differ at both returns.

| Literal run | Length | Distinct labels that must already agree at entry | Agreeing slots in the fitted decks |
|---|---:|---:|---:|
| Raw [29:33) | 4 | 4 | 65 |
| Raw [37:50) | 13 | 10 | 61 |

When operation words are equal, both decks undergo the same position
permutations. The set of labels that share a slot is therefore invariant
through the run. The model enforces the equality of the operations and
the implied agreement of each read label's entry slot. The audit checks
these agreements on the physical replay at both ends of each run.

The frozen 52-symbol Eyes deck continues through 54, 54 and 52 body
symbols. The first unreadable raw indices are 55, 55 and 53.
All coordinates are zero-based and header-inclusive. All 1,036 target
cells were exposed, and the complete 317 symbols in the fitted panels
inform the position constraints.

The synthetic control shares the same panel lengths, opening operations
and E1/W1 same-offset equality mask over the first 56 body symbols.
It was generated with equal operations at the designated runs.
Its numerical repeat patterns within the runs can differ from the Eyes.
The verifier re-encodes all 317 planted symbols and checks every returned
witness. The 52-symbol runs start from hints that preserve the first 24
observations and independently shuffle the remaining cards.

At depth 52, the control and Eyes finish in 4.5 and 46.6 seconds,
respectively. The Eyes search starts at 1.56 seconds. All exact searches
use 16 workers. At depth 56 the plant finishes in 10.4 seconds. The Eyes
run starts search at 1.49 seconds and reaches its cap at 90.6 seconds
with 235,130 conflicts and 1,191,586 branches. The 56-symbol fit remains
unresolved. The solved witnesses establish compatibility of the two
read equalities with the observed prefixes. The plaintext and the
interpretation of the intervening divergent block raw [33:37) remain
open. The returned 52-symbol fit uses different operations at raw 33,
34 and 35. It does share the operation at raw 36, where the ciphertext
differs.
