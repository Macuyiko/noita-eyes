# Frozen streaming-codec layers before homophonic plaintext recovery

N06's static raw-glyph search has calibrated recovery but no plaintext lead.
This NEW experiment tests three explicit state updates, rather than adding
exceptions to N06 or expanding N05 after evaluation. Ledger H01's historical
BRANCHES_A_B_FINAL_20261018.md was inspected for scope: its cipher exclusions
depend on asserted plaintext-equality policies and do not establish plaintext
for this ciphertext-only language test. Its broad 'unconditional' conclusions
are not inherited.

## Three executable feature models

For every panel, reset independently and process ALL symbols including the
first. Derive one code k_t per canonical ciphertext card c_t:

1. **delta83:** k_t=(c_t-c_(t-1)) mod 83, with c_(-1)=0.
2. **move_front:** reset deck=[0,...,82]; k_t is c_t's current rank; remove
   that card and insert it at the deck front.
3. **move_back:** same numeric initial deck/rank emission, but move the card
   to the deck back.

Decode plaintext with one fixed homophonic map f(k_t) for the entire corpus.
The initial numeric order/state is frozen, NOT a recovered Noita key. No free
deck permutation, controller, operation table, per-panel key or crib is fitted.
Each feature transform is exactly reversible given its codes. Carrier choices
among a letter's codes remain additional entropy; full historical encryption
would not be identified by language-like output alone.

After the first emission, no adjacent ciphertext doubles imply nonzero delta
codes, nonzero move_front ranks, or move_back ranks other than 82. Thus these
models naturally accommodate no doubles while allowing all 83 output labels
via 82 homophonic rank/code values. This differs from a small-rank-alphabet
move-to-front screen. The first code is not dropped or assigned a known header
meaning. All positions are zero-based, header-inclusive, half-open.

## Frozen inference and split

Load and validate ALL 1,036 symbols from data/corpus.json, the sole target
corpus. Derive code streams only in memory and record original/derived hashes.
Use exactly N06's four alphabets, frozen language resources and Markov-plus-KL
objective; import only that small NEW experiment's hash-pinned fitting helpers.
The old workspace is not an executable dependency.

Use the same first-two-thirds training and remaining suffix split, eight
250,000-proposal restarts, 15->0.5 temperature, fixed proposal mixture and
600-second safety timeout PER feature/mode/dataset. Select each key by training
only before any suffix scoring. Score windows within each side/panel only.
No transform/alphabet/budget/seed is selected after evaluation. All three
features and four language modes are reported, including failures/gibberish.
The full canonical data were previously inspected: no blind holdout exists.

## Recovery gates and matched controls

For each of the twelve feature/language combinations:

- Require the same reserved-text/constant/unigram objective sanity gate as N06.
- Generate two NEW full-length planted texts at offsets 6,000 and 9,000 of the
  resource's reserved final 20%. These are not Noita cribs; earlier source
  excerpts and earlier synthetic examples were already exposed.
- Allocate 82 usable codes among occurring plaintext letters, at least one per
  letter, distributing the rest greedily by frequency/(count+1), capped at each
  letter's occurrence count. Usable codes are 1..82 for delta83/move_front and
  0..81 for move_back. Randomly assign codes to groups; pick each emission's
  code uniformly from its letter's pool, then run the exact forward codec.
- Retry carrier choices at most 100 times to observe all 82 usable codes and
  all 83 ciphertext labels. These plants automatically have no ciphertext
  doubles. Synthetic data are calibration, never replacement analysis data.
- Fit with the SAME two-million-proposal budget; both planted cases must reach
  >=90% training and suffix character accuracy and beat constant baselines.
  If a gate fails, no real/control fit for that combination is allowed. A
  failure is UNKNOWN, not a cipher/language exclusion.

After each gate passes, fit real data and the SAME eight per-panel-renaming raw
ciphertext controls for all twelve combinations. Rename before applying the
codec. Fix every value in E1[1:25] plus 66 and 5. These preserve raw within-panel
repeats/equalities, selected isomorphs and overlapping dependencies, adjacency
and common literal openings; not every other cross-panel literal copy survives.
Identical per-combination fitting/selection budgets apply. Model selection over
three features/four alphabets is part of the search, not free significance.
Control counts are descriptive, not p-values or a solved threshold.

Base seed 2026102706. Combination seed adds 100,000*feature_index and
10,000*mode_index in the orders above / N06 mode order. Plant seeds add 100+i,
real fitting adds 300, control fitting adds 500+i. Raw control permutations use
base+400+i (shared across all combinations). No language-key tuning on suffixes.

## Verification, acceptance and stop

Before real fitting, unit-test inverse codec replay on planted/random streams.
Independently regenerate synthetic texts/codes/raw ciphertexts and replay
frozen decoding. For move-to-end codecs, independent verification must use
card-to-position updates instead of the fitter's actual-deck list implementation.
Use the independent scalar Counter-based language scorer from N06, not the
fitting objective implementation. Record all hashes, model/key costs, fit
scores, frozen texts and control outcomes. A global rename is not automatically
an invariance of a numeric/deck codec, so do not use it as an informative null.

A positive lead requires coherent full-panel meaning AND suffix generalization
relative to matched controls, followed by independently evidenced encoding and
prediction. No likelihood score alone solves the puzzle. A negative heuristic
result excludes nothing beyond showing that this bounded search found no lead.
Stop after these twelve fixed combinations and audit; do not add variants or
reinterpret isolated words as success. Append a concise ledger record and run
the core verifier before presenting any new baseline claim.
