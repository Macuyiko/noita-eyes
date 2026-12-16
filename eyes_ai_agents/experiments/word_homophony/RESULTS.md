# N369 — word-aware direct homophony: calibrated, no plaintext lead

The adapted word-based method passes both fresh natural-prose recovery gates
at346/348 and348/348 reserved characters. Admitted Eyes/control fits both give
incoherent complete texts; all18 complete strings (2054 characters) were read.
Occasional recognizable words are not cribs. The control scores slightly
better on the frozen reserve. No mechanism, key, language or plaintext is found.

This separately reopens N06 direct static homophony with new lexical information
and coordinated word moves. It is NOT a digraph result: fresh general prose
can be encoded by83 ordinary character homophones, while83 distinct fixed pairs
cannot encode arbitrary prose. Neither construction is established for Eyes.

Model: a shared83-entry map to English37 lowercase/digits/space; raw[0] external.
No code order, decoder transform, crib, alternate alphabet or language search.
All1036 raw cells retained:9 external IVs and1027 decoded characters. Training
raw[1:floor(2n/3))=679chars, reserve348. All target/source prose already exposed;
fresh keys/carriers, same-author resource calibration, not a blind/cross-author
test. Plant0 has80 training types; plant1 and both target/control have83. Unseen
plant0 types limit full-key identification despite high character recovery.

Objective: unchanged English37 quad+KL score plus lexical token log probabilities.
Each token's probability is0.9*empirical training-word probability +0.1*geometric
length/IID-character spelling fallback. The fallback covers OOV and empty tokens
and penalizes long unknown strings. Word counts and all scoring parameters use
the same normalized first70% source; the final truncated source token is included.
No score weight was tuned on target or calibration outcomes. This heuristic sum
is not claimed to be a normalized fixed-length cipher likelihood or a replication
of the N368 papers.

Each fit has8 starts x250000 nominal proposals, T15->0.5.64% single-type
reassignment,16% letter swaps,20% whole-word proposal. A proposed space+word+space
assigns every involved raw type consistently and changes all its occurrences;
distinct types may merge into one letter. Source words of length1..12 are drawn
by training frequency; panel/start are sampled within training. Inconsistent
repeated-type assignments are rejected. Proposal probabilities are asymmetric;
acceptance is an optimization heuristic, not exact posterior sampling.

| Dataset | Reserved recovery | Training total / character / lexical |
|---|---:|---:|
| Fresh plant369001 |346/348| -2054.869677 / -975.793291 / -1079.076386 |
| Fresh plant369002 |348/348| -2060.079404 / -1022.075573 / -1038.003831 |

The true-key training objective equals the selected objective for both plants,
checked only after frozen selection; no refit. This is not a uniqueness proof.
Plants use final20% offsets27000/30000, minimum2 aliases per occurring character,
and legal carriers avoiding the preceding raw symbol including the random IV.
No full83 coverage conditioning, replacement or key/carrier resampling.

| Frozen reserved score | Eyes | N242 control |
|---|---:|---:|
| Combined total | -2802.931433 | -2753.064565 |
| Per character | -8.054401 | -7.911105 |
| Character component | -1708.194897 | -1678.230911 |
| Lexical component | -1094.736536 | -1074.833654 |

One comparator, not a p-value. N242 preserves full/split counts, bigrams,
endpoints and repeated4gram multiplicities but not all higher contexts; raw
training3gram counters differ. All83 target/control types occur in training;
there is no untrained-key suffix fill. Keys are frozen by training selection
before reserve scoring. The nominal F83->37 map family costs83log2(37), about
432.4bits, before resource/model/selection costs; this does not establish an
intended construction or plaintext meaning.

All4fits/32starts/8million nominal proposals finish, no timeout/retry/tuning.
Counts:5,119,240 reassignment attempts;1,280,286 swaps;1,600,474 word attempts;
165,570 inconsistent word attempts;7,834,430 scored trials;535,848 accepted
local attempts and13,349 accepted word attempts (including possible no-ops).
No effectiveness is inferred from acceptance counts.

Independent checker imports no producer/optimizer. It rebuilds the full dense
character model via the pinned Counter helper, word counts and trie via an
independent sorted-prefix construction, lexical fallback parameters and scores;
checks32 random-key native objective fixtures and16 Python word-assignment
consistency fixtures; regenerates2072 full fixture raw cells/key/carrier/source
offsets; checks all864 retained best/final/checkpoint maps, scalar objectives,
selection within1e-6, frozen keys, full outputs, metrics, gate and counters.
It does not replay all stochastic choices/native mutation paths or prove global
optimality. Code for those paths is retained and hash-bound.

Producer session48724 and checker exited0/PASS. Baseline verification follows
ledger recording. Corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Result SHA256:
`55a847464cdb175722914bdf234a22b030855cb2f30c7af2744113aa143d34ef`.
Exact source/character/lexicon/trie/key/producer/plan hashes are in result.json
and check.json. Raw coordinates zero-based/header-inclusive/half-open; no old
workspace dependency or execution. Full puzzle remains unsolved.

The ordinary static model has no lead under this stronger calibrated attack.
Do not infer its general exclusion or extend into lexical weights/word lengths/
languages/headers after failure. A next use of word-based inference needs a
separately justified construction and its own full recovery gate.
