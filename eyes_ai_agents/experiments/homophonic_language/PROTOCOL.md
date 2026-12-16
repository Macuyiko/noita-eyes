# Direct static homophonic language recovery: frozen experiment

## Model and scope

One fixed map f:{0,...,82}->A decodes every canonical ciphertext cell to one
plaintext character. Several glyphs may map to the same character; there are
no fitted deck-operation rows, cribs, per-panel maps, exceptions or alignments
asserted as plaintext. The four candidate alphabets/conventions are frozen:
English a-z with/without space; Finnish a-z, ä, ö, å with/without space.
All four are hypotheses. Language or plaintext identity is not established.

This is a decipherment model, not a unique reversible encryption algorithm.
An encoder can choose among a letter's homophones while avoiding the preceding
ciphertext symbol, but its carrier choices remain extra entropy/parameters.
Even readable output and replay would not by themselves identify the historical
carrier mechanism. Mapping description cost is 83*log2(|A|) bits plus alphabet,
language-model and selection costs; source text/cribs are not free parameters.

Reopening motivation: ledger C02/C03 retire invalid fitted-row homophone and
degenerate frequency tests, not static raw-glyph homophony. No old merged
codebook or claimed letter mapping is imported. A heuristic failure is UNKNOWN,
never an exclusion of this family or of a language.

## Independent language resources and score

Use the Project Gutenberg UTF-8 texts of Conan Doyle's Adventures of Sherlock
Holmes (1661) and Juhani Aho's Rautatie (10481), respectively:
https://www.gutenberg.org/ebooks/1661.txt.utf-8
https://www.gutenberg.org/ebooks/10481.txt.utf-8

They are generic public-domain language resources, NOT hypothesized Noita
plaintext. Retain raw bytes including notices; strip only Gutenberg start/end
boilerplate for modeling. Normalize NFC/lowercase, retain the alphabet letters;
other runs become one space in spaced modes or are removed in unspaced modes.
Train on the first 70% of normalized characters. The next 10% is an objective
sanity check, the final 20% supplies synthetic recovery text only. Exact raw,
normalized, model, implementation and corpus hashes must be recorded. Download
and freeze resource hashes before fitting anything to the real ciphertext.

Build a normalized order-3 character Markov model with add-0.5 unigram smoothing
and recursive lower-order interpolation strength 20 for bigram, trigram and
quadgram conditionals. Score each within-panel four-character window by log
P(character | previous three), plus a fixed -N*KL(decoded monograms || resource
unigrams) term. All training positions contribute to monograms; windows never
cross panel/split boundaries. No temperature or score-weight tuning on Noita.

Before fitting, the reserved sanity-check text must outscore every constant
character output and a seeded independent-unigram output of the same lengths.
If not, that mode is inadmissible. This explicitly checks C03's all-e pathology.

## Fitting and evaluation

Load and validate all 1,036 symbols solely from data/corpus.json. The first
floor(2*panel_length/3) cells of every panel, including the first symbol, are
training; the remaining suffixes are retrospective evaluation. The entire
corpus has been inspected previously. No untouched historical holdout exists.
Ciphertext values are not treated as letter values. Coordinates are zero-based,
header-inclusive, half-open.

For each admitted mode fit exactly eight seeded simulated-annealing restarts,
250,000 proposals each. Initialize each glyph's letter from the resource
unigrams. Use 80% single-glyph reassignment and 20% two-glyph assignment swaps;
propose letters uniformly. Temperature drops exponentially from 15 to 0.5 nats.
Freeze the highest-training-score key across restarts BEFORE computing suffix
scores or inspecting rendered suffix text. Track current and best keys separately.
Numba may compile the fixed loop; compilation does not count as fitting.
Per-fit safety timeout 600 seconds means UNKNOWN, never exclusion.

## Recovery gate and matched controls

For EACH mode, two synthetic nine-panel plaintexts have the same 1,036 lengths,
taken at offsets 0 and 3,000 of the reserved final 20% of its resource. Allocate
all 83 cipher labels among occurring plaintext characters, at least one per
character and two if adjacent repeats require them; distribute remaining
homophones greedily by frequency/(current_count+1), never more than the
character's occurrence count. Randomly assign labels to these groups and
encode by seeded random homophone choices excluding the immediately previous
cipher label. Retry carrier choices at most 100 times to observe all 83 labels.
These are calibration inputs, never replacement analysis corpora.

Use the SAME eight-restart/two-million-proposal fit. Both synthetic cases must
achieve >=90% training AND suffix character accuracy and beat the constant
baselines before that mode may fit real data. Known keys and plaintext are used
only for this recovery audit, not by the fitter. A gate failure is a capability
failure, not a language or cipher-family exclusion. No real fitting of that
mode follows its failed gate.

For every admitted mode use identical fitting and selection budgets on the real
corpus and eight per-panel random label-permutation controls. Fix every label in
E1[1:25] plus 66 and 5, preserving the shared literal openings, all within-panel
repeats, adjacency, selected isomorphs and overlapping dependencies. Other
cross-panel literal matches are not all preserved. This is limited specificity
calibration, NOT a discovery p-value or proof of meaningful plaintext. A global
relabeling is an invariance check rather than a useful null for arbitrary f.

Seed is 2026102705. Mode order is en_space, en_letters, fi_space, fi_letters;
mode seed adds 10,000*mode_index, plant seeds add 100+i, real seed adds 300,
control permutation seeds add 400+i and fitting seeds add 500+i. For fresh
cases no key/seed/budget may be chosen after inspecting results. The external
texts and synthetic text are ordinary modeling resources, not author clues.

## Acceptance, audit and stop

Record all mode gates, complete mappings, score components, frozen prefix/suffix
texts and key hashes, even if the best text is gibberish. A positive lead must
generalize on suffixes, outperform matched controls without a constant-output
collapse, and have independently interpretable full-panel meaning. There is no
automatic 'solved' threshold from language score. Never change the alphabet,
crib, temperature, split or budget after evaluation to rename failure success.

Independently recompute scalar language scores and frozen decoding without
importing the fitting loop; test delta-score updates against full recomputation.
Run the core verifier before reporting a baseline claim. Record the outcome,
limitations, commands, hashes and exact scope in ledger.csv. Stop after this
bounded experiment; full mechanism/key/plaintext and independent prediction
requirements for the overall solve goal remain unchanged.
