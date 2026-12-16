# N665: folded physical prefix-tree key recovery

Revisit D33/S8/K41 swap-and-right-rotate from N500..N506 with a materially
different exact encoding. The fixed41-slot read window was already known;
do not claim it as new information or repeat the failed guided-key search.
Use one physical state per distinct ciphertext prefix (shared reset), not
separate histories per panel. Add redundant AllDifferent occupancy at every
live-card state. Independent per-card trie arc consistency prunes domains;
full native constraints couple all partner swaps. N503's heuristic used a
prefix tree, while N501's native model had separate histories. No old executable
framework is imported or run.

Model:83 uniquely labelled cards in one arbitrary COMMON initial order. Input
h in0..40 emits deck[h], swaps positions h and(h+33) mod83, then rotates right8.
Known-state ciphertext decoding uniquely determines h; each update is invertible.
This window guarantees no identical adjacent outputs for every input word since
the emitted card moves by41 to a slot outside the window. That universal rule
and fixed offsets are hypotheses, not established properties of Noita's cipher.
Raw0 is external; all raw1 onward retained (1027 cells). Explicit retained
coordinates t map to raw t+1. Analysis still loads all1036 corpus cells.

Hypothesize only offsets1 onward of E2[39:71)~E2[74:106),
E4[57:90)~E5[58:91), E4[68:102)~W4[71:105) as equal input heads. Convert
to retained coordinates once. No Caboose/stutter equalities, language, numeric
eye order or initial-key recipe. These assumptions are not ciphertext facts.

Train E1,W1,E2,E4,W4,E5:667 retained cells. Reserve W2,E3,W3:360 cells.
All actual target data historically exposed: retrospective evaluation only.
All three word hypotheses lie in training. Freeze first key before checking
reserve; freeze a consistent training-only bijection of decoded source head
names before scoring all360 reserve inputs. No reserve key selection, no key
enumeration, no initial-order identity requirement beyond physical prediction.

Before native large fits:12 tiny oracle cases over5/7 cards, physical positives
and forced-double negatives, must match full common-key enumeration. Validate
folded-state domains against literal known-source physical states. Fresh source
seed665000 draws one83-card key and head assignments that preserve the full
target retained-prefix-tree topology and the same three copied input words.
Head variables per word/prefix equivalence class, sibling heads distinct;
source-only16-worker10-second first-feasible generation with random hints.
No retries/resampling/coverage repair. Output/input/key hashes and observed
training coverage recorded. Generation uses full topology, including reserve:
explicitly exposed structural conditioning, not an untouched holdout design.
No source truth or initial-key hint enters recovery.

Budget:600 nominal total seconds per large fit,16 workers, seed665, first
solution only, no hints/restarts. Source must recover a physically valid key
whose training-frozen input-name mapping predicts all360 reserve inputs exactly.
If UNKNOWN, incomplete mapping, mismatch or invalid replay: stop target admission.
Then no actual fit and no mechanism exclusion. If gate passes, same configuration
fits actual training and physically decodes reserve; compatibility is not meaning.

Falsifier: exact scoped INFEASIBLE needs independent certificate before an
exclusion claim; UNKNOWN is never exclusion. Audit source generation/word and
tree topology, per-card domains, tiny oracles, frozen keys, exact physical/
inverse replay and reserve scoring. Record code/corpus/input/key/model/plan
hashes, status, timing and ledger. Do not expand offsets/window/reset after fit.
