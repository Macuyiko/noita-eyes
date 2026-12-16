# Shared initial order recovery from known pair outputs

Executable model:13 cards, fixed pivot0, input selects i<j in1..12,
emit unordered card identities at i,j, update0<-i,i<-j,j<-0. Five static
auxiliary inputs leave cards unchanged. Pair chart supplied for this
calibration. All panels start from one shared unknown card arrangement.
All66 head pairs permitted; no repeated-word hypotheses, language, or
alphabet cap. Common reset is a model assumption, not established fact.

Inference: represent current card positions as symbolic initial slots.
Try each initial pivot identity. Each observed pair has two possible
left/right orientations, imposing an inequality between its symbolic
slots. Maintain transitive order closure and reject cycles. Move slot
owners according to the chosen orientation. Reject any emitted pair
containing the current pivot identity. At a panel boundary reset slot
owners but retain all initial-slot inequalities. Any terminal partial
order can be topologically sorted to produce a concrete initial deck.

Falsifier: exhausted initial pivots/branches exclude only this supplied
chart/common-reset model. A node/time cap is UNKNOWN, never exclusion.
Budget200000 DFS nodes and60 seconds per supplied-chart calibration;
first witness only, no post-run retries or cap increase. No actual Eyes
key search or numeric-chart enumeration until recovery is calibrated.

Four fresh physical sources644000..3, lengths of all nine panels, random
shared initial deck and random pair+auxiliary label chart, iid71 input
codes over66 pair heads+5 static auxiliaries. Inputs unconditioned, no
copying target equalities. Train on panels E1,W1,E2,E4,W4,E5 (673 raw
cells), freeze first recovered initial deck, then decode reserve panels
W2,E3,W3 (363 cells) from that reset. Gate: all four controls find a
compatible train key, reproduce all reserve input codes exactly without
refitting, and pass independent replay. All source data freshly generated;
target entire1036 already exposed but not fitted here. Failure stops
actual admission, not model exclusion or more unchanged search budget.

Tiny checks compare initial-order existence with exhaustive physical
decks on bounded small examples, including negative traces. Independent
audit must enumerate branch semantics by direct physical replay on tiny
keys, regenerate all sources with inverse-position updates, and replay
each recovered/frozen train+reserve decode. Source/input/key/code hashes
and raw zero-based/header-inclusive/half-open convention recorded.

This is a substantially different history-inference route from N612-N615
unknown pair-chart/relative-map CSPs. It supplies a chart and tests common
initial order; success is not blind arbitrary-chart recovery, an actual
Eyes key, language or plaintext. N636 numerical charts were tested under
word hypotheses; a later properly registered ciphertext-only/common-reset
numeric-chart test would have different premises.
