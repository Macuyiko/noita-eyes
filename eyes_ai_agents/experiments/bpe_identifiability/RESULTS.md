# N381 — learned BPE grammar replay alone is non-identifying

This is a negative control for a proposed success criterion, NOT recovered
plaintext or a cipher key. The BPE explanation remains open. The result does
not exclude natural-language BPE, a bounded83-total-token dictionary, continuous
unsegmented self-training, or other constrained tokenizer constructions.

Two actual greedy learned ordered grammars replay every raw cell of the Eyes,
the phase-preserving control and an unrelated random stream. The random stream
has7 adjacent doubles. Therefore these grammar-existence/replay checks do not
explain no-doubles or distinguish the Eyes from nonsense.

## Construction independent of target text

Take base symbols a,b and word types w_i=a^i b for i1..83. Weight wordi by
3^(83-i), train83 greedy weighted adjacent-pair merges, without crossing training
word boundaries. The learned rules are ab->c1, a c1->c2, ..., a c82->c83.
Each w_i becomes ci. There are85 total vocabulary symbols, but only83 ci symbols
need appear in output. Thus arbitrary output sequences over83 symbols admit
expanded a/b strings that re-encode under ONE frozen learned grammar.

Proof of greedy choice: at step t the winning pair is a followed by the current
suffix token, with weighted count F=(3^(r+1)-1)/2, r=83-t. The only competing
pair is aa, with count G=(3^(r+1)-2r-3)/4. F>G. Left-to-right replacement of
the winning unequal pair cannot overlap. Target encoding uses these same ordered
rules across whole panels. No learned rule has a left parent containing b, so
no merge crosses a codeword boundary. This also proves full-panel replay from
the independently checked per-word merges. Twelve smaller versions pass.

The weighted training text is deliberately contrived and astronomically large
if materialized. It is represented exactly with integer counts; it is not a
plausible natural-language training source or proposed historic puzzle process.
The expanded a/b strings are constructed counterexamples, not decryptions.

## Self-training diagnostic

Use the same83word types with weights equal to full observed raw frequencies
PLUS1 for every type. Apply greedy pair merging until each training word is
one token, with a frozen3486-merge bound. This uses FULL exposed counts and is
explicitly a fitted witness, not prediction. The actual, control and random
cases each stop after92 merges:94 vocabulary symbols,83 final output types.
Their codewords again re-encode the full streams exactly. Actual and phase
control have identical unigram counts and consequently IDENTICAL training input
and grammar. That training was deduplicated; it is not independent recovery.
Training words are separate units, so this does not establish universality for
continuous whole-message training without pretokenization/boundaries.

## Audit and implication

Producer and independent checker exit0. The latter imports no producer and uses
marked replacement positions, exact closed-form pair counts and a-run parsing.
All345 merge steps, winner/tie order, word expansions, full ordered rule lists,
6216 target-mode raw cells,269066 expanded-mode characters, damaged rule-order
negative, RNG/source/control/hash bindings pass. Both modes received the SAME
procedure and limits on actual/control/random; no settings were changed after
evaluation. Compatible grammar is not linguistic recovery or an optimizer gate.

The next meaningful BPE work must distinguish a plausible readable compact
explanation from constructions like these.83 observed symbols alone cannot be
promoted to83 total grammar symbols. Restrictions on alphabet, total vocabulary,
training scope, boundaries and inference need to be explicit and independently
justified or honestly conditional. A valid learned grammar and exact replay
are necessary checks, but insufficient evidence of solving the Eyes.

All1036 canonical cells unchanged, treated only as output symbols with no header
meaning asserted. Raw0based/header-inclusive/half-open; expanded character
coordinates separate. Entire source/target previously exposed; no holdout claim.
Exact input/code/grammar hashes in result.json; result/checker hashes in check.json.
User-forbidden two-row/hold-swap work not rerun; no old code executed.
