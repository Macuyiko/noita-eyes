# Entry-top condition for equal ordinary-deck selector words

Model: a deck is a bijection position->label. At each step apply a selector's
fixed POSITION permutation, then emit position0. The emitted card remains at
position0 until the next operation. Compare two arbitrary starting decks,
not necessarily the same reset or history. If the SAME sequence of position
permutations is applied, the relative label bijection maps every corresponding
emission AND the starting position0 cards to each other.

Thus an observed equal-selector-word hypothesis at full[s:s+L]~full[t:t+L]
requires the isomorphism to extend LEFT by ONE cell, provided s,t>0. This is
a necessary condition, not a characterization of compatible selector words.
It is not required merely by equal plaintext under homophonic/state-dependent
selector choice, output-before-move conventions, or general encryption.

Targets EXACTLY three N35 equal-selector premises: E2[39:71]~E2[74:106],
E4[57:90]~E5[58:91], E4[68:102]~W4[71:105]. No alignment search, offset change,
new inferred words or selector/key fit. Budget three finite left extensions.
If any fails, the conjunction used in N35 cannot describe this ordinary model;
N35's formal conditional group implication can remain true but vacuous. Do not
claim the underlying deck family or equal plaintext generally is excluded.

Sole corpus data/corpus.json all1036, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Positions zero-based/header-inclusive/half-open; previous indices s-1,t-1
explicit. All data/windows already exposed. No train/holdout or blind claim:
this is a retrospective theorem/cipher-premise audit, not forecasting plaintext.

Recovery/mechanics: exhaustive all degree3 initial-deck pairs and all ordered
two-permutation words (6^4=1296 cases), plus32 fixed-seed degree83/length40
supplied-operation cases. Every generated window+entry must admit one
bijection. Negative fixture has isomorphic emitted words but conflicting
entry heads; detect exact collision. Global affine renaming of all target
labels preserves exact outcomes, full counts/repeats/copied contexts: mechanical
invariance NOT statistical evidence. No null significance calculation.

Independent checker must prove the relative-bijection condition algebraically,
check source-grounded contradiction pairs by raw coordinates, re-evaluate
all three windows and left extensions, verify mechanics and hash bindings.
UNKNOWN where a test does not exclude; no solver/runtime exclusion. Do not
resume the shelved unknown-key SAT search. Record this exact scope in ledger.
