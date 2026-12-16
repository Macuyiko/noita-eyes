# N14 — macro-move recovery for the unchanged keyed endpoint-rank model

## Justification, fixed model and falsifier

Keep N08's exact model: one shared unknown 83-card initial deck Q; each observed
card emits its pre-update rank, then moves to front; one arbitrary homophonic
rank-letter map F. No per-panel deck, crib, supplied plaintext equality,
operation table or source selection. No cipher-family or alphabet expansion.

N13's sparse repeat-only objective overfits and remains failed. A separately
declared POST-EVALUATION no-refit N08 diagnostic finds true full keys score
better than selected wrong keys on BOTH splits in all eight plants, unlike N13.
See experiments/keyed_rank/DIAGNOSTIC_PROTOCOL.md and
results/keyed_rank_diagnostic.json. This motivates testing deck-neighborhood
mixing, NOT enlarging the prior budget or claiming previous failures succeeded.

The only change from N08 is the proposal distribution within its 45% deck
moves: one third adjacent swap, one third arbitrary transposition, one third
single-card insertion at a different position. The remaining 55% map moves
and the score, initialization, temperature, restarts and proposal count stay
unchanged. Each proposal is counted once regardless of deck distance.

Falsifier for recovery: either fresh plant of a language mode fails >=90%
training AND frozen-suffix character accuracy, or fails to beat constants.
Then no real/control fits for that mode. Failure/timeout means UNKNOWN for the
cipher/language, not exclusion. Do not add seeds, tune temperatures, select
different alphabets or expand moves after looking at evaluation results.

## Exact move update

Reversing the order of two initial cards A,B (old A before B) increases A's
first-occurrence rank by one in each panel where A occurs before B (or B is
absent), and decreases B's first rank by one where B occurs first (or A absent).
All repeat ranks are unchanged. Sum these contributions over every pair whose
relative order a macro move reverses. This is exact, not a local approximation.

An i<j transposition flips (Q[i],Q[j]), (Q[i],Q[k]) and (Q[k],Q[j]) for i<k<j.
Insertion i<j flips (Q[i],Q[k]) for i<k<=j; insertion i>j flips (Q[k],Q[i]) for
j<=k<i. Deduplicate affected first-occurrence cells; update code membership and
language-window caches on acceptance only. Best states must be copied, not
aliased to the current key.

## Budget, sources, split and fresh calibration

Sole target corpus data/corpus.json: all nine full arrays, 1,036 cells.
Coordinates zero-based, header-inclusive, half-open. First floor(2*n/3) cells
per panel train; remaining suffixes evaluate a frozen training-selected Q/F.
All real data have been previously inspected; no blind historical holdout.

Keep N06's pinned resources, normalization, English/Finnish space/letter modes,
interpolated conditional quadgram + monogram KL objective and sanity controls.
Per fit: 16 seeded restarts ×1,000,000 proposals =16million, exactly N08's
budget. Restart0 Q is numeric; others random. F initialized from resource p1.
Temperature15 to0.5 nats exponentially. Deck move positions are uniform among
allowed positions; arbitrary transposition and insertion choose distinct slots.
Map moves:80% uniform-letter reassignment,20% swap rank assignments. A600second
per-fit safety timeout is UNKNOWN; incomplete fits are not admitted.

Two fresh plants per mode use N08's exact generator with new reserved offsets
30,000/33,000 into the resource's final20%, index6/7 to that generator, and new
random Q/F/carrier seeds. All nine lengths,82 nonzero ranks,83 observed cards,
no adjacent duplicate ciphertext, max100 carrier retries. Those offsets do not
reuse the eight N08/N13 gate passages. The fitter receives only ciphertext
prefixes, not the true key/map/plaintext/ranks. Recovery is character accuracy,
not exact Q identity (unobserved choices/symmetries can remain).

Seed2026102713; mode adds10000*index; plant adds100+i; real adds300; eight
controls add500+i. Shared raw control permutations use base+400+i. Restarts
add their index. Freeze key with highest training objective before evaluation.

## Controls, independent audit and stop

Before fitting, test all three deck move types and F reassignment/swaps on
synthetic examples against independent actual-card replay and full scalar
rescoring, for accepted AND rejected moves. Check changed-code membership,
window caches and best states. No target key fitting during mechanics tests.

Both fresh gates must pass before a mode fits the real corpus and eight SAME
raw-ciphertext controls as N08: per-panel renamings fix E1[1:25] labels plus66
and5, preserving panel repeats, registered isomorphs, adjacency and common
openings. The real and every control receive identical model/fit/selection
budgets. Controls need not preserve other cross-panel literal copies; interpret
this limitation explicitly. Counts/fragments are not discovery p-values.

Independent checker imports no optimizer, regenerates plants/carriers/controls,
replays actual decks, checks source/key/code hashes, scalar objectives, gate
decisions, all full lengths, frozen suffixes and budgets. Record macro proposal
and acceptance counts. Report fit cost log2(83!)+83log2(alphabet_size), plus
selection/model costs; carrier entropy remains unidentified. A language-like
fit alone is not a recovered historical cipher. Coherent meaning and frozen
generalization relative to controls are leads requiring separate verification,
not automatic satisfaction of the full goal.

Stop after these gates and any conditionally admitted fits; preserve N08/N13
failures and the no-refit diagnostic, add concise ledger evidence and run
python -B verify.py. Do not promote a timeout, score, fit or synthetic success
into a Noita exclusion or solution.
