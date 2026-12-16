# N2255. Exact substitution minima on two stutters

Common deck reset at raw 1. Zero-based header-inclusive coordinates.
All four prefixes exposed, no prediction split or language claim. Compare
E1/W1 [25,50) and E4/E5 [21,43) including their actual shared histories
from raw 1. The rest of the corpus is outside this question. No other
plaintext ties. Count aligned substitutions, no indels. Two fixed shifts
assigned by head on the 82-slot ring. K at most 37 for construction.

## Lower bound

Undo the swaps symbolically as in N2247. Identical histories give equal
inputs and states by unique decryption. Within each pair, the static token
names agree exactly when the same physical position was selected.
Track the phase difference in units of second shift minus first, modulo
its order 2, 41 or 82. Start at zero and allow any final difference.
For a non-edit the difference stays constant and token equality must
coincide with zero difference. For an edit charge one and allow increments
-1, 0, 1, dropping even the requirement of distinct inputs for that step.
This relaxation includes every key. The synchronized version permits only
increment zero. Minimize total cost by dynamic programming then minimize
edits on equal ciphertext among shortest paths. The three orders agree.

| scope | E1/W1 edits (silent) | E4/E5 edits (silent) |
|---|---|---|
| unrestricted classes | 4 (0) | 8 (2) |
| same class on every edit | 8 (0) | 12 (1) |

Forbidding all silent edits is impossible on E4/E5 even without the cost
limit. Tokens agree at 38 but disagree at 39, so identical inputs at
38 would give zero phase difference at both reads and require an edit
at 39. Ciphertext agrees at both.

## Attainment

One shared key per row using shifts 17 and 19. The free row uses 22
heads, with edits at E1/W1 25,28,33,36 and E4/E5 21,24,28,32,35,37,39,41.
35 and 39 both emit 54 on both panels. The synchronized row uses 20 heads.
The example positions need not be unique. Pad unused positions to 37 if
desired. Neither construction is a full-corpus solution.

Sample shortest paths returning to zero, favoring no silent E1 edits.
Choose class bits consistent with steps. For each non-edit join the two
token coordinates by their required phase difference. Translate each
connected component to unused slots, greedily reusing input positions
of the appropriate class. Budget 2000 attempts per row, stopped upon
replay. A saved key and tapes re-encrypt all 182 body reads for each
case. Independent synthetic traces for 85 representative shift pairs
check the token identity and that the bound never exceeds planted edits.
No statistical enrichment test. Run python -B experiments/hold2_edit.py.
Hashes and replayable keys are in hold2_edit.json. Key digest encodes
83 deck bytes followed by 82 shifts with 255 for disabled heads.
