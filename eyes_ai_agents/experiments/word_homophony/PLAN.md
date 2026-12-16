# N369 — homophone-aware word proposals with a lexical score

Frozen before fits. Previous N368 was progress: source review and exact tests
identified how bijective pattern rules incorrectly forbid homophone group merges.
This is an adapted heuristic, NOT replication of either published solver.

First calibrate on ordinary static83-type homophony, reopening N06 with new
word-level score and coordinated word moves. One shared F83 -> English37
lowercase/digits/space; raw[0] external IV. No initial order, transform, alternate
language/alphabet/header search. Digraph recovery is NOT assumed established
or tested by this simpler benchmark;83 distinct pairs cannot encode arbitrary
natural prose. No mechanism/language/PT is established for Eyes.

Sole corpus1036 raw cells:9 external +1027 output characters. Raw positions
zero-based/header-inclusive/half-open. Train [1:floor(2n/3))=679characters;
reserve348. Select on training only, write frozen key before suffix/full output.
All target/resource prose previously exposed; retrospective, not blind prediction.

Resource unchanged cached EN source/normalization and first70% English37 quad
model N282. Build word counts by splitting that same normalized first70% at
spaces, including the final truncated token if any. Full word dictionary used
for scoring. For proposing, only source words with length1..12; include explicit
leading/trailing spaces. Frequency-proportional draw. No target cribs.

Objective = existing quad+KL score PLUS sum over space-delimited tokens of:

 log(0.9 * source_count(word)/total_word_count + 0.1 * Pspell(word)).

Pspell(w)=a*(1-a)^len(w)*product_c p(c|nonspace), with a=1/(1+mean source
word length), p from the unchanged smoothed unigram model. It includes empty
tokens; source dictionary excludes empty tokens. Thus OOV words pay a length
and character cost instead of one cheap UNKNOWN token regardless of length.
At panel/split boundaries score observed fragments as tokens with the same
fallback. This is a declared heuristic sum, not a normalized fixed-length
Bayesian cipher likelihood. No weight/lexicon tuning after evaluation.

Each fit8starts x250000 nominal proposals, T15->0.5 exponential. Random initial
F from source unigrams.64% one-type reassignment,16% two-type letter swap,
20% whole-word proposal: draw a source word by frequency, panel uniformly,
eligible start uniformly in that training panel; impose space+word+space on
the types in that span, updating all their occurrences globally. Repeated types
must receive one letter; distinct types may merge. Reject inconsistent proposals.
This proposal need not be reversible/symmetric as a Markov-chain sampler;
Metropolis-style acceptance is used only as an optimization heuristic, not
claimed posterior sampling. No extra cleanup, adaptive moves or budget changes.
Record current key/score every10000steps, best/final and proposal counters.
600s between-start safety guard -> UNKNOWN, not exclusion or partial success.

Two fresh natural-prose plants use final20% source offsets27000/30000, full
nine output lengths1027, keys/carriers369001/2. Assign minimum2 aliases per
occurring character then allocate to83 by freq/(aliases+1); shuffle once.
Uniform legal carrier except previous raw label, including external random IV.
No full83 coverage conditioning/resampling/replacement. Prose is exposed and
same-author/resource, not a cross-author source test. Fit seeds369100/369110.
Both must finish and recover>=90% of348 reserved chars (>=314) to admit
actual369500 and unchanged N242control369600. Both plants run before gate.

Same nominal fitting/selection budget on admitted actual/control. N242 preserves
full/split counts, bigrams, endpoints and repeated4gram multiplicities, not all
higher contexts; verify raw3gram counters differ. One comparator is not a
p-value. Lead requires coherent complete output and independently validated
prediction/meaning, not a score advantage or isolated words.

Before fits:32random-key objective comparisons against Python scalar score;
merge/contradiction word examples;16fixed word-proposal assignment/consistency
fixtures; source lengths/inverse plants. Max4fits32starts8m nominalproposals.
Independent checker imports no producer/optimizer: Counter quad hash helper,
word counts/trie/fallback/proposal corpus hashes, all preflights, key/carrier
source RNG, all best/final/checkpoint maps and scalar objectives, frozen
selection/outputs/reserved metrics/gate/counters. Not every stochastic proposal
or global optimality. Record true-key score only after selection, no refit.
Append ledger, update only ledger manifest hash, verify.py. Old workspace unused.
