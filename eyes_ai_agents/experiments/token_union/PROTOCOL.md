# N45 — exact small-subset selector-union certificates after N44

## Model, question and exposure

N44calibrates a reserve-cycle/top-swap recovery method but finds no zero-prefix
key for Noita or16structure-preserving controls. That heuristic result is NOT
an exclusion. Preserve it, its original gates and its complete audit. N45asks a
different, exact necessary-constraint question; it does not retune N44or fit
letters, language, suffixes or a different alphabet.

Use EXACTLYthe N44mechanics:83distinct raw cards, one shared unknown initial
deck/top H, nonzero selectors1..82, swap selected card with top, emit, advance
all82reserve slots forward1while fixing top; globally at most26active selectors.
All first cells ordinary. No extra updates, homophones, plaintext alignments or
header exceptions. This is a cipher hypothesis, not Noita fact.

With Hfixed, the exact token transfer law gives selector residue
`q_b+t mod82` for token b at time t. Let O_bbe its SETof observed training time
residues. Every compatible key must place `q_b+O_b` inside ONEset Uof size<=26,
and qmust assign DISTINCTreserve positions. These constraints do not require
English meaning. Use the same prefix-only data, no fitted N44q or letter maps.

## Frozen subset and exact search

Reject Hif it equals any panel's first output, recording that coordinate.
For every other H, independently derive all82token residue sets. Sort tokens by
decreasing distinct-residue count, decreasing occurrence count, then raw token
label. Freeze the first8tokens as the tested subset, in that order. Fix the
first token's q=0by the same global cyclic gauge; no key class is removed.

For these8sets ONLY, search every injective assignment of their distinct
positions0..81whose union of shifted sets has size<=26. Depth-first, fixed row
order, positions0..81in increasing order (first row fixed0). Prune whenever a
position is already used or the partial union has>26bits. Memoize ONLYfully
failed states `(next_row,used_positions,union)`; never cache an interrupted state
as infeasible. No score, language prior, value reordering or truth-based start.

Hard per-top budget500,000position tests, counting root initialization once
and EVERYtried position including already-used/pruned positions. Check budget
BEFOREeach such test; do not overshoot. No wall timeout. Retain counters,
complete selected pattern sets, ordered search transcript digest, any subset
witness, memo counts and terminal status. A proof finishing at exactly the cap
is allowed; needing another test makes UNKNOWN_BUDGET, never exclusion.

- UNSAT_SUBSETproves no full key for THATtop/model/cap/prefix, even though only
 8token rows were needed. Retain the exact rows/positions/union proof binding.
- SAT_SUBSETis ONLYnecessary-subset compatibility, NEVERa full-key witness;
  untested tokens may contradict it. Report UNKNOWN_FULL_MODEL.
- UNKNOWN_BUDGETis not an exclusion or compatibility result.

Only if ALL83top hypotheses have independently checked exact top-zero or
UNSAT_SUBSETcertificates may this precise model be excluded. Otherwise the full
model remains UNKNOWN. Do not expand the subset, node cap, alphabet or update
recipe after inspecting target results. No qcompletion or translation follows.

## Corpus, split, work and controls

Sole analysis corpus data/corpus.json, all1,036canonical symbols, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates zero-based/header-inclusive/half-open. Use each firstfloor(2*n/3)
cell,688total, with causal reset/token histories and all first symbols. Load
suffixes for input integrity only; no target suffix calculation/key selection.
All data/model failures were previously exposed; this is a retrospective exact
deduction, not a blind target prediction or independently sampled observation.

Apply the IDENTICALsubset-selection/search/budget/admission policy to target
and16N44raw controls, reusing their already frozen N18context/count-preserving
permutations and seeds. Verify every original raw/split histogram, equality/
copy/motif mask and no-double property. Do not weaken those controls to get a
different rank. No significance claim from their refutation frequency.

Maximum17full screens x83tops x500,000tests=705,500,000tests, before exact early
rejections/completion. Record actual work. Overlapping subset states/related
top hypotheses are not independent statistical replications.

## Preflight/recovery checks before any target constraint search

Seed namespace2026102845; domain-separated SHA256role seeds, same construction
asN44with namespace changed. Fixed recipes below; no retries/replacements.

1.64degree5cases from one Random(seed('tiny',0))stream: first32random initial
   decks/2nonzero selectors/3panels of12uniform selector inputs, then32arbitrary
   no-adjacent-equal raw corpora with3panels length12(first uniform0..4,later
   exclude previous). Enumerate all5top hypotheses. For each nonzero-top branch
   use ALL4tokens, cap2, and compare the exact subset result to all4!reserve
   permutations with first chosen token at0. UNKNOWNtiny fails admission.
2.16full degree83positive plants, Random(seed('positive',i)): random initial
   deck,26distinct nonzero selectors, canonical9panel lengths with uniform
   selector inputs. Every supplied true key must mechanically satisfy the FULL
   token constraints and search must find SATon its frozen8token subset within
   the SAME500,000test cap, without receiving truth. Record actual raw coverage;
   this calibrates subset feasibility, not unknown full-key or character recovery.
3.Explicit budget fixtures at0,1,7tests: no counter may exceed its exact cap;
   interrupted states stay UNKNOWN. Corrupt subset witnesses (duplicate position,
   wrong union, over-cap union) must be rejected. Tiny full exhaustive oracle
   and single-row negatives check pruning soundness and exact terminal scope.
4.16global renamings of the first full positive transport its ALREADYselected
   token subset/row order and true H; verify identical time-residue rows and
   subset feasibility. This is transported-subtest invariance, NOTclaiming that
   label-tie-sensitive default subset selection or search timing is equivariant.

Producer uses direct token ownership and82bit integer rotations/unions.
Independent checker imports no producer/fitter: inverse token ownership,
literal occurrence sets, independent position-table mechanics. Validate SAT
witnesses directly. Independently re-enumerate every claimed UNSATwith reverse
position order/frozenset unions and its own failed-state cache, without truth.
Require complete verification before claiming a top or full-model exclusion;
an incomplete audit remains pending/UNKNOWN. Replays are verification, not extra
selected fits. Verify all exact counters, scopes, corpus/key/code/control hashes.

Require all preflight oracle/positive/budget/invariance checks before target.
Any failure stops target fitting, is preserved and does not exclude a cipher.
No old workspace implementation is imported. Keep N44/N42reports unchanged.
After results/audit, append ledger and reviewed ledger-only manifest hash; run
python -B verify.py. A subset certificate or a narrow model exclusion does not
recover the historical key, meaningful9panel plaintext or solution predictions
required by the unchanged full solving objective.
