# N171: fresh text recovery passes; no actual plaintext lead

Two fresh English-letter passages and their global relabellings pass the newly
frozen character-recovery gate:686/688 and688/688prefix characters,348/348suffix
characters on every fit. The actual nine-panel output is incoherent, despite
outscoring16/16matched controls on training and15/16on suffix language score.
The selected actual letter map is also incompatible with the full bag encoder:
some frozen prefix phase domains have NO survivors after the suffix. This is
an exact statement about this selected map, not an exclusion of the family.

The N170strict gate remains failed. This experiment prospectively addresses
observed-character recovery with new passages/keys rather than arbitrary
smallest-phase or absent-glyph identification. The engine ANDworker are byte
identical to N170, as checked before preparation and by the independent audit.
Language resource, model, score, fitting seeds, initializer, operators, budgets
and selection rules are unchanged; no evaluated N170key is a supplied start.

The hypothesis/regularizer is a fixed83->26English-letter map, ordinary first
symbols, with every inverse-image letter pool admitting shuffle-bag rounds on
prefix. Empty letter classes and arbitrary per-panel initial partial rounds
are allowed. English, homophony, bag drawing and the first-symbol interpretation
remain hypotheses. No plaintext/isomorph alignment or creator clue is assumed.

Generic cached Gutenberg1661first70%trains the N06interpolated order3Markov
logscore minus monogramKL. Fresh calibration passages are final20%offsets30000/
31500, length1036each; source keys171001/171002, globalrenamings171101/171102.
The resource has previously been used; these are not independent authors or
unseen historical data. There are TWOdisjoint passages, not four independent
samples. All synthetic source choices are recorded; no coverage/no-double
conditioning, carrier rejection or passage replacement was used.

| Case | Prefix correct /688 | Suffix correct /348 | Exact map entries /83 | Full bag encoder compatible |
|---|---:|---:|---:|---|
| plant0_original | 686 | 348 | 80 | False |
| plant0_conjugate | 686 | 348 | 80 | False |
| plant1_original | 688 | 348 | 80 | False |
| plant1_conjugate | 688 | 348 | 81 | True |

Each source pair was fitted/frozen before either truth or suffix comparison.
All four meet the >=90%train/suffix CHARACTER threshold before the actual fit.
Map agreement below83is explicitly not exact key recovery; source0also has two
misdecoded prefix characters and its selected LM score exceeds truth by0.477nats.
The new gate does not establish population-wide recovery or historical meaning.
Bag encoder compatibility is independently reported, not hidden or made part of
character accuracy. No N170result was relabelled as a strict-gate pass.

All21fits complete all8restarts x250000attempts:168restarts,42million proposals.
The21first-partition initializers are prefix-derived at cap26, not true pools.
Moves are60%glyph reassignment,20%glyph swap,20%whole-letter-pool swap; exact bag
validity is hard and every admissible trial receives a complete LM score.
Temperature15->0.5and strict highest training score/earliest restart selection
are frozen. No timeout, retry, extra seed, new header/language variant or
suffix-based key selection was used. No full-data refit followed evaluation.

The actual map has training score-2362.9163754993233 and suffix score
-1434.8666338508735. The matched control5has better suffix score
-1372.719065863133. All16controls preserve full prefix/suffix per-label
histograms, pinned contexts, per-panel equality patterns and no doubles;
their per-panel bijections disagree globally. They receive identical fitting
and selection budgets. The rank is DESCRIPTIVE: no calibrated pvalue, no
independent-window replication, no automatic meaning or cipher identification.
All17actual/control selected maps have empty full bag phase domains somewhere.

All nine complete actual decoded strings were read and no coherent complete
English text identified. They are retained without fragment cherry-picking
in TARGET_OUTPUT.txt and report.json. That manual meaning assessment is not
a mathematical impossibility proof. A wrong heuristic key can be incoherent;
the model/language/other headers remain unresolved rather than excluded.

For every frozen letter map, ALLprefix-admissible phases are fixed as domains.
Suffix observations filter those fixed domains; no suffix-selected phase or
map update occurs. The legacy minimum-prefix-phase point choice is separately
reported (actual129duplicate violations). Empty full domains refute the frozen
map under the bag model, regardless of which prefix phase might have been
chosen. A surviving domain only proves encoder compatibility, not a recovered
historical phase/key. Source character success and encoder-state uncertainty
therefore remain distinct.

Independent main audit verifies504saved initial/best/final keys, every saved
score/selection, literal prefix-only NPZ layout and histograms, initializer
witnesses/first path, source RNG/physical draws2072cells, control provenance and
invariants, input/model/key/code/runtime hashes,1024map/stream fixtures and
ALL256new trace moves/scores/temperatures/RNGdecisions. Trace attempts153/63/40;
outcomes10noops,108hard rejects,78Metropolis rejects,60acceptances. Three damaged
fit artifacts are rejected. It does NOT replay all42million compiled attempts.

The producer and main audit share N169's occurrence/block-index helper for
phase reporting. A separate independent segmentation audit therefore rebuilds
all21prefix/full phase-domain sets and legacy violations from literal blocks,
verifies monotone suffix filtering and rejects3damaged domain artifacts. It
imports no solver/producer. The descriptive review binds complete actual text,
decoder hash and comparison to audited scores; no new fitting or selection.

Full1036actual symbols remain unchanged in sole data/corpus.json. All analysis
coordinates are zero-based/header-inclusive/half-open. Search uses
full[0:floor(2*n/3))688; original348suffix cells are absent from workers and
all actual cells had previously been exposed. This is retrospective validation,
not an untouched historical forecast. Other encodings/languages, dynamic maps,
external-header interpretation or general bag models are not ruled out.

No meaningful plaintext, historical key, established language/mechanism or
solution is claimed. All public resource bytes are cached; no HTTP, external
code execution, game execution or contact occurred. Core code/data unchanged.
Baseline verification follows ledger registration.

| Artifact | SHA256 |
|---|---|
| PROTOCOL.md | 75700b87c331e8ba8ebe4175d3eed9d28bd37fc1c68480609b434244b1a894fc |
| engine.py | 4235481daaa9e0d71e92d92f1d18bc4853687eed29601377422518967664ad6e |
| worker.py | aefcc2236f145f426f10ace5061fb742f99f6de756c7fd0ff8cabd36a450c523 |
| prepare.py | bd41c20812bb4295fb07c3a267bcf19451deb6fc1be27f5912afff76aa3bc34f |
| run.py | 37c359abbc267152a2f6cc1594efdf8d8704478656feb1558e284d83f66a3cb4 |
| inputs.json | ed9408363c9a0e96574398e40417499b268dc2de36412237734fdc80c95046e0 |
| model.npz | 059f90b49965d8b4cca8e8e3909a37668441c73df018d8883b3987c56e0c652b |
| preflight_audit.json | 5ea85143c07c14fc19ba813063f6dcc34115a373d510815b4b9c34ca95514dee |
| trace.npz | 36ac2015eaa08755f658c4c8c816ed03243520c78d6abcc8d3ed9c665c4b2c5b |
| report.json | b66588261b8a76f1cbe8173cf80aff98558b98278f26fe06963a72445d4aaa1c |
| check.py | c6a45c4a5ca3c8b741723d10acd1a1d134bd1fd86dab4b20bb14c904d7f5e38e |
| audit.json | 5e42c109f81aa5f694651bcf1c0f624c761001f15bb0b86f9116e0760c3e2ef8 |
| phase_audit.py | 309bbba5653aa14b29b2b2888ba0422903f67ecd9d05b26426a0da72bcfed3e9 |
| phase_audit.json | 77f521e08a51a3770229ae6c076e0f4407bec2998b5499edfd91bcca0c7ecf27 |
| review.py | 6640a730cfa2e26d7654f9c384432c72dddda22f7424aa7103a96d1ec0f575a5 |
| review.json | 5422c9a441bb69c0dce627356411a204477cf1d5445a881c5c54aeadb59f180d |
| TARGET_OUTPUT.txt | c0b5c4645525ffc5096e9c8e9481bea7306fb88281708439467331cb6220e632 |
| data/corpus.json | 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276 |
