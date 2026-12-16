# N368 — transferable word-level idea; no off-the-shelf endpoint solver

The useful next method is a **homophone-aware word-span proposal**: choose a
candidate word/phrase, impose its letters on every involved endpoint type,
and update all occurrences of those types together. Require only that repeated
types agree, allowing different types to merge into one character. Check the
complete codebook afterward if retaining N346's distinct-pair hypothesis.
This is an adaptation to be calibrated, not an implemented/published Eyes attack.
It changes endpoint grouping, unlike a global alphabet permutation.

Two primary methods were inspected beyond abstracts:

* [Ravi and Knight2011](https://aclanthology.org/P11-1025.pdf) use type-level
  sampling with word/character language information and Bayesian channel priors.
  Their space-free case also samples word boundaries. It supports many-to-one
  type assignments, but does not supply the paired166-type/83-unique-codeword
  solver. Its reported historical recoveries are not locally replicated here.
* [Hauer, Hayward and Kondrak2014](https://aclanthology.org/C14-1218.pdf) generate
  coordinated word-based key mutations and score word plus character models.
  Their main pattern-equivalence rule and transpositions preserve a bijective
  letter pattern, so a literal port cannot learn our unknown endpoint grouping.
  Their published performance does not establish our adaptation's recovery.

The2025 general-bigram paper repository timed out. Its algorithm is UNREVIEWED,
not rejected or adopted from a search snippet. No repository/code was executed,
and no creator/provenance/status hunt was performed. Three exact search queries:

1. `site.aclanthology.org decipherment homophonic substitution combined language models Hauer Kondrak`
2. `site.aclanthology.org decipherment Bayesian many to one homophonic expectation maximization Nuhn Knight`
3. `digraph substitution cipher unknown digraph alphabet cryptanalysis research paper`

Three distinct paper-page opens; only the two accessible papers' method sections
were revisited. Tool-rendered text snapshots are retained with hashes, not raw
PDF bytes, authenticated revisions or complete implementations. Sources and
selection were chosen after N367's failures; no blind discovery is claimed.

Our exact applicability probes establish these boundaries:

* The entire1036 raw corpus stays unchanged. With raw[0] external, expand each
  remaining value c to endpoint types(2c,2c+1). This produces2054 type occurrences
  over166 types in nine separate panels. Mapping those types to characters is
  exactly a static nonoverlap pair decoder. Distinct pair values are an extra
  inventory restriction; duplicate pairs can instead be legal encryption homophones.
  Neither model is established as the Eyes construction.
* `noon` from raw[0,1] with codewords(no,on) is valid with distinct pairs, despite
  four different endpoint types. Bijective pattern matching forbids that merge.
  Raw[0,0] cannot yield `noon`, because each repeated endpoint must agree.
  Across388 exhaustive small cases,220 have a consistent type assignment;
 194 permit distinct pairs;204 consistent cases fail bijective pattern equality.
  These finite counts are not estimates of Eyes probabilities or cipher status.
* In a restricted deterministic-type Dirichlet channel, holding aggregate
  plaintext-character counts fixed makes the integrated channel probability
  independent of grouping.96 exact Fraction checks verify this factorization.
  Thus that channel term alone cannot distinguish those same-count partitions.
  This is our deduction about the restricted channel, not the full published
  source/word score and not a claim that its concentration parameter never matters.

For the last point, let n_v be the fixed count of endpoint type v, f(v) its
character, N_a=sum(f(v)=a)n_v, K the type alphabet and beta the total symmetric
concentration. The sequential predictive product equals

    product_v rising(beta/K,n_v) / product_a rising(beta,N_a).

The numerator is assignment-independent; only N_a enters the denominator.
The checker independently groups events by plaintext row, rather than replaying
the producer's global-event loop. It also enumerates full two-codeword tables
to verify all388 type/pattern cases and inversely reconstructs every corpus
expansion. Source anchors and all input/plan/code/snapshot hashes pass.
This is a mathematical/applicability audit, not solver calibration or plaintext.

No language fit, actual/control search, crib, key or prediction was produced.
Known-source prose and all Eyes data were already exposed. Coordinates remain
raw zero-based/header-inclusive/half-open; expanded endpoint positions are
explicitly2*(rawposition-1)+parity. No source text supplies an instruction here.

Next implementation should test jointly changing the types needed for whole
words, with a language score that rewards coherent words, on fresh natural-prose
homophonic examples before an Eyes fit. Enforcing bijective word patterns or
merely replacing the current entropy penalty with a sparse channel prior would
not address the demonstrated grouping problem. A fresh recovery protocol must
specify the model, vocabulary/score, moves, controls and gate; publication results
and these exact toys do not satisfy that gate.

Corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Result SHA256:
`df7f0fce9336a089c781934aa7d4cc72a5b73e1ebc92427c15d99053a0c87102`.
Producer and independent checker exited0; checker PASS. Overall puzzle unsolved.
