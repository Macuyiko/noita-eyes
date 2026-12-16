# N13 — synthetic-only initial-key-invariant rank-letter recovery gate

## Scope, justification and falsifier

Keep N08's exact unknown-initial-deck move-front/homophonic model; do not add a
new cipher family. N08 missed both key components, and M01 proves that repeats'
pre-update ranks equal distinct other cards since their previous occurrence,
independent of the initial deck. Test whether masking only first occurrences
lets a language optimizer recover the rank-letter map without fitting a deck.
This is a new optimizer capability test, not a rewritten N08 success.

No Noita key/map search or real/control fitting in this experiment, even if a
gate passes. Only load data/corpus.json for the complete nine panel lengths and
hash; no benchmark is silently substituted for the analysis corpus. Synthetic
fixtures are explicitly calibration data. A passing gate permits a separately
frozen full-recovery design, not a solution claim. A failed gate is UNKNOWN,
never a model/language exclusion or a reason to expand seeds/budgets.

Falsifier for this recovery method: either fresh plant for a mode fails to
recover >=90% of characters at repeated-card positions in BOTH training and
frozen suffix, or fails to beat every constant-letter map in training/suffix.
No claim about accuracy on masked first occurrences or the full historical key.

## Language model and missingness

Use the same cached N06 English/Finnish resources, normalization and four modes
en_space,en_letters,fi_space,fi_letters. N06's first 70% remains language-model
training. Build a joint four-character distribution from empirical counts C4,
smoothed with 20 times the product of N06 smoothed unigram probabilities:
P4=(C4+20*product(p1))/(number_of_training_quadgrams+20).
For each pattern of missing positions, SUM P4 over those character axes. Score
each overlapping within-panel window by log marginal probability of its known
characters. All-missing windows contribute zero. Do not concatenate across
panel boundaries or collapse gaps. Add N06's negative monogram KL for only the
known positions, using their total count as denominator. The objective is a
composite score, not a true independent-window likelihood or significance test.

Mask first occurrences with sentinel code 0; repeated-card ranks are nonzero
because planted carrier streams exclude rank0/adjacent repeated ciphertext.
Fix sentinel mapping to one extra missing-character index and NEVER mutate it.
All other ranks have one homophonic letter assignment. Missingness depends on
the generated rank/card history, not independent erasures; planted recovery
must test the actual mechanism, not just randomly masked easy substitutions.

## Budget, split and fresh plants

Per fit: eight independent restarts, 250,000 proposals each (two million total),
N06's map-only budget. Randomly initialize each rank from resource p1. Mutations
select rank 1..82 uniformly: 80% uniform-letter reassignment, 20% assignment
swap with another rank 1..82. Temperature decreases exponentially 15 to 0.5
nats. Reuse the small restart's exact local score-update machinery only;
mechanics/caches must agree with full recomputation before fitting. A 600-second
per-fit safety timeout means UNKNOWN; no extra restarts or retained partial fit.

Within each synthetic panel, first floor(2*n/3) symbols train the map; freeze
the highest training-score restart before computing suffix accuracy or score.
Repeat masks/ranks are derived causally from the full ciphertext: suffix ranks
may use its observed prefix history, but no suffix letters choose a key.

Two fresh plants per mode: N08's generator with reserved resource offsets
18,000 and 21,000 into the final 20% (index 2 and 3), new seed 2026102712 plus
10,000*mode_index+100+plant_index. Generate all nine full lengths, 82 nonzero
homophonic carrier ranks, random common initial deck, up to 100 carrier retries
to cover all 82 ranks and 83 cards. Preserve N08's frequency allocation and
uniform within-letter carrier choice. True Q/F/plaintext are hidden from the
fitter; record them for independent audit only. Fit seed is plant seed+1000;
restart adds its index. Do not reuse N08's exposed plant text/key as a new gate.

## Controls, verification and stop

Eight planted fits get the SAME fitting/selection budget. Constant-letter
baselines are exhaustively enumerated under the same masks; they are score
nondegeneracy diagnostics, not a cryptanalytic null. Match-score sanity checks
must preserve exact missingness rather than substituting unmasked text.
There are no real-data null fits until a new full-key protocol admits them.

Before fitting: independently replay actual-deck ranks on synthetic mechanics;
test repeat-rank initial-key independence under random initial decks; verify
all 16 missingness-pattern probability tables against scalar counts; test
accepted/rejected map changes, swaps, caches and best-state snapshots against
full scoring. Independent post-run audit regenerates all fresh plants, checks
raw/coded/plain/key hashes, repeats/masks, scalar scores, key hashes, budget,
training-only selection and repeated-position train/suffix accuracies.

Coordinates are zero-based, header-inclusive, half-open. All actual Noita data
have been exposed historically; no blind target holdout is claimed. Record
exact corpus/resource/model/code/protocol/key hashes, seeds, texts with '?' at
masked cells, coverage counts, all gates and limitations. Stop after eight
planted fits and audit; append ledger entry, retain N08 unchanged, and run
python -B verify.py. Full mechanism/key/plaintext recovery remains the active
overall objective, not this intermediate capability gate.
