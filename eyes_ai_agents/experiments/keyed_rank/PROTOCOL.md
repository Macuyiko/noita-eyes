# Joint unknown initial deck / rank-letter recovery

## Model, motivation, and exact scope

Each panel resets an 83-card deck to ONE shared unknown permutation Q. Observe
card c, emit its pre-update rank k, and move c to the front. Decode one fixed
homophonic character map F(k). Q and F are the only fitted parameters; there
are no per-panel keys, cribs, supplied plaintext equalities, operation tables,
formatting exceptions or old row-codebook letters.

Move-back is not an independent arbitrary-key model: reverse Q and complement
k to 82-k. This equivalence, repeat-rank initial-key independence, and the local
adjacent-Q-swap rule are model-conditional M01 results, not Noita cipher facts.
See docs/RANK_INITIAL_STATE.md and its synthetic mechanics tests. They motivate
an efficient exact local-update optimizer; they do not show this cipher was used.
N07's negative fixed-numeric-deck result remains unchanged.

Given Q and code ranks the stream transform is reversible. F is many-to-one;
carrier choices among a letter's ranks remain additional entropy/parameters.
A language-like fit alone does not identify historical encryption mechanics.
Key cost is log2(83!) + 83*log2(|alphabet|) bits, plus all model/alphabet/source
and selection costs. Unconstrained/unidentified parts are not historical keys.

## Corpus, languages, and split

The sole target corpus is the full validated data/corpus.json, all 1,036 cells,
including position zero of every panel. Coordinates are zero-based,
header-inclusive, half-open. First floor(2*length/3) cells per panel are training;
the remaining suffixes are retrospective evaluation. This entire corpus and
its alignments were previously inspected; no blind historical holdout exists.
Fit Q/F on training ONLY and freeze them before computing any suffix score.

Keep exactly N06's frozen four English/Finnish space/letter alphabets, resource
hashes, normalized interpolated character-Markov + monogram-KL objective and
nondegeneracy checks. Neither language nor any alphabet is established. Language
resources are not Noita cribs. Reuse only the small new restart's language code,
not any old workspace as an executable dependency.

## Frozen optimizer and budget

Per fit, 16 independent seeded restarts with 1,000,000 proposals each. Restart
0 initializes Q to numeric order; the other 15 initialize a random permutation.
Initialize F from the resource unigram distribution. Temperature falls
exponentially from 15 to 0.5 nats. Each proposal is:

- 45%: swap a uniformly chosen adjacent pair of Q positions. Exactly update
  the earlier observed first-occurrence code in each panel, as M01 states.
- 55%: mutate F, with 80% single-rank uniform-letter reassignment and 20%
  two-rank assignment swaps, as in N06.

Maintain exact current codes, decoded characters, code-position membership,
monograms and affected language-window caches. A Q move changes at most one
code cell per panel. Delta scores must match full recomputation, including
membership after accepted/rejected moves. Keep current and best states separate.
Select the highest training-score Q/F pair only; suffixes cannot choose keys.
Numba compilation is not fitting. A 600-second per-fit safety timeout produces
UNKNOWN; no partial run or search exhaustion proves infeasibility.

## Recovery admission and controls

For each mode, use two fresh plaintexts at offsets 12,000 and 15,000 in the
resource's reserved final 20%, with the canonical nine panel lengths. Allocate
82 usable nonzero ranks among occurring characters, at least one per letter,
then greedily by frequency/(count+1), capped by character occurrence count.
Randomly assign rank groups, sample a random initial 83-card permutation, and
choose ranks uniformly within each letter's group. The move-front forward
encoder automatically avoids adjacent repeated ciphertext. Retry carrier
choices at most 100 times to observe all 82 usable ranks and all 83 cards.

The fitter receives only the generated ciphertext prefixes, not the planted
Q, F, rank stream or plaintext. Use the SAME 16-million-proposal budget. Both
cases must recover >=90% training AND suffix characters, and beat all constant
outputs, before the mode may fit real data. Exact Q/F identity is not required:
symmetries/unobserved choices may leave several compatible keys. Plaintext
accuracy, independent stream replay and correct suffix decoding are the gate.
A failed gate stops real/control fitting for that mode and means capability
failure/UNKNOWN, not an exclusion of Noita, endpoint ciphers or a language.

After admission, apply identical fitting and selection budgets to real data and
eight per-panel-renaming raw-ciphertext controls. Fix all labels in E1[1:25]
plus 66 and 5. Preserve raw within-panel repeats/equalities, selected isomorphs,
adjacency, overlapping dependencies and common openings. Other literal
cross-panel matches need not survive. Each mode uses the SAME raw controls;
no rejection frequency or best-looking word is a discovery p-value.

Base seed 2026102707. Mode seed adds 10,000*mode_index in N06's mode order;
plants add 100+i; real fit adds 300; control fitting adds 500+i. Shared raw
control permutations use base+400+i. No seed, mode, Q initialization, budget,
temperature, score or source may change after observing evaluation results.

## Verification, acceptance, and stop

Before real fitting, compare every local mutation type (accepted and rejected)
against full mechanics/scalar rescoring on synthetic examples. Independently
recompute full code streams from actual card lists, frozen plaintexts, source
hashes, scores and planted accuracies without importing the optimizer. Audit
that every admitted fit completed the frozen budget and used training selection.

Record Q/F arrays and hashes, costs, all frozen texts/scores, gates and controls.
A positive lead requires coherent full-panel meaning and suffix generalization
relative to matched controls, then separately evidenced carrier mechanics and
prediction; no score threshold completes the overall solve goal. A negative
heuristic result excludes nothing. Stop after this fixed experiment and audit;
preserve N06/N07 outcomes and append a new ledger record. Run the core verifier
before reporting baseline claims. The puzzle remains unsolved unless all
overall goal criteria are actually independently achieved.
