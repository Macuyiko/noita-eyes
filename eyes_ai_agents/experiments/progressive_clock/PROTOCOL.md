# N21 — fixed numeric progressive alphabet, full-corpus recovery

## Motivation, model and falsifier

The cached CodeWarrior0 Analytical Overview, Progressive-Alphabet Ciphers
section (lines380–383), describes moving a cipher alphabet by one per letter.
This is a classical hypothesis, NOT authenticated Noita construction evidence.
N20's invalid composition/30-period claims supply no motivation or plaintext
equalities here. N01's three-window constant83-cycle rejection remains valid
in its scope; this experiment does NOT assume those windows have equal plaintext.
N07 did not test this positional transform. N17's failed primitive recipe is
not expanded, rekeyed or given an added alphabet layer.

Freeze ONE recipe, at every panel position i including the first:

    code_i = (ciphertext_i - i) mod83
    plaintext_i = F(code_i)

F:0..82->character is a single unknown static homophonic map. Inversion is
ciphertext_i=(code_i+i)mod83. Clock resets to0 per panel, step+1. No unknown
initial deck, extra phase per panel, header removal/IV interpretation, negative
step, step search, skip/no-repeat clock, crib or plaintext alignment is fitted.
A common phase shift would simply relabel F, not be an independently recovered
parameter. Numeric labeling is part of this hypothesis, not a known cipher key.

The transform alone does not guarantee no repeated ciphertext. Plants impose
the observed no-double property through carrier selection; inference does not
claim the clock itself explains it. Carrier entropy remains unestablished, so
even good language alone would not authenticate a historical encryption method.

A plaintext lead needs coherent COMPLETE outputs in the named language AND
frozen-suffix score above ALL16same-budget controls, then separate complete
replay/meaning evidence. Gibberish, isolated fragments, calibration or high
control rank alone falsify that conjunctive lead criterion. Heuristic failure
is UNKNOWN, not proof excluding a language/progressive cipher.

## Data, fitting, evaluation and exposure

Load and validate all1036symbols from data/corpus.json; sole analysis corpus.
Canonical coordinates zero-based, header-inclusive, half-open. Derived streams
exist only in memory and reports; do not replace/truncate the corpus.

Reuse unchanged N06 English/Finnish space/letters modes, pinned resources,
Markov-plus-monogram-KL model and optimizer. Language counts use first70%of
each resource. Same per-fit8restarts×250000proposals, temperature15->0.5,
80%map reassignment/20%entry swap,600second safety timeout UNKNOWN. Fit each
panel's first floor(2*n/3)cells (688total); freeze highest TRAINING score key
before scoring remaining348suffix cells. N-grams do not cross panel/split
boundaries. No model/seed/budget/source selection after suffix evaluation.
All Noita data were exposed previously: retrospective, not blind prediction.

## Recovery gates and controls

Preflight both full1036character passages for EVERY mode BEFORE any fitting.
Two fresh frozen starts in each resource's final20%:offset24000 and25200.
These are disjoint within mode and not previously used plants; normalized
language modes can share underlying words and are not independent sources.
Resources are calibration, never Noita cribs. No unavailable passage replacement.

Allocate83code labels to occurring characters: at least1each, at least2for a
character doubling within a panel, then greedily maximize frequency/(count+1)
with label count capped at that character's total occurrences, as in N06.
Shuffle labels once per plant. Pick a code uniformly from that character's
pool EXCEPT those making ciphertext_i equal ciphertext_(i-1). If a singleton
pool becomes unavailable, reject that entire carrier draw. At most100draws
must yield all83raw labels and all83codes; otherwise explicit UNKNOWN_CARRIER,
no target/control admission. Keep exact failed-draw counts and key/input hashes.

Both plants per mode must recover >=90%TRAIN and suffix characters, beat
best constants on both splits, finish all8restarts and pass true-language vs
constant/independent-unigram sanity before that mode gets target/control fits.
Sanity uses N06's unchanged reserved70–80%passage, fresh fixed random seed.
Failing calibration forbids target/control fitting for that mode.

Draw16GLOBAL raw-label permutations, shared across modes, BEFORE fitting.
These preserve every raw literal copy, equality/isomorph pattern, panel length,
per-panel histogram up to that common renaming, full0..82alphabet and no
doubles. Apply permutation BEFORE subtracting position. They disrupt the
numeric addition structure the hypothesis uses, unlike raw static-map fitting.
Translations are absorbed by F, so do not mistake every possible renaming for
an informative contrast: each actual draw must change the transformed code
stream and NOT be equivalent to any single global code relabeling on observed
cells. Verify via the complete original-code->control-code pair relation.
If any draw degenerates, stop as UNKNOWN_CONTROL, do not resample.
These are retrospective numeric-structure sensitivity controls, not p-values.
Each admitted target/control gets the identical2million-proposal budget.

## Verification, budget and stop

Seed2026102720; modes N06order add10000*index; plant/fit adds100+plant_index,
sanity adds200, target fit300; control rawpermutation base+400+i, fit500+i.
Maximum8gate+4target+64control fits=76fits/152million proposals. No extension
to other clock steps/phases, transformations, alphabets or language resources
after evaluation. Report all four modes, gate failures/UNKNOWNs and frozen texts.

Before target fitting: reused N06mechanics/cache tests; synthetic random and
planted full-length inverse codec checks with wraparound; independent rotating-
wheel implementation (not subtraction); all16null invariants/nondegeneracy;
prefix-only fit/suffix separation checks. Independent checker imports no
optimizer: rotate an explicit83symbol wheel to derive codes, regenerate fresh
plants/carriers/raw controls, rebuild scalar language scores, verify hashes,
restart seeds/budgets, frozen selection/text/accuracy/constants/ranks and all
gate decisions. Keep any original reports untouched after evaluation.
Record code/source/model/input/key hashes and log2(L^83)map cost (not evidence
of historical correctness). Append concise ledger entry and run python -B
verify.py. Full meaningful decryption remains the objective, not calibration.
