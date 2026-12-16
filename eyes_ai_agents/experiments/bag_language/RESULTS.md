# N170: perfect synthetic character recovery; strict structural gate fails

The first fresh English-letter source and its global relabelling both recover
all688prefix and348suffix characters correctly. The combined preregistered
gate nevertheless FAILS: the frozen smallest-prefix bag phases produce42/49
suffix duplicate violations. The remaining source pair and all17actual/control
fits are UNRUN. No Eyes plaintext, key, language or mechanism is recovered.

This is new inference, not a longer N06/N169 run: language search keeps every
letter pool bag-valid on the prefix and includes whole-pool letter swaps.
N169's arbitrary20pool actual witnesses are not treated as true or supplied
to this experiment. Initial pools come from the first N169-style direct
partition of EACH new prefix at cap26; they are arbitrary data-derived starts.

Model hypotheses are one83->26English-letter map, ordinary first symbols,
without-replacement homophone pools with arbitrary refills/initial partial
rounds per panel/pool. Empty letter classes are permitted. The LM/score is
the unchanged cached N06 en_letters Markov3 minus monogram KL, trained on the
first70% of generic Gutenberg1661. The new passages are from final20% offsets
24000/25500. The generic book was already exposed in other tests; it is not
an Eyes crib or a genuinely unseen independent language resource.

Eight restarts x250000attempts per fit, two completed fits:4million attempts.
Moves are60%single-glyph reassignment,20%two-glyph swap,20%whole-letter-class
swap. Each valid proposal receives a complete LM recomputation. Prefix-valid
pools are a hard constraint; removal validity uses the hereditary bag lemma.
Temperature15->0.5, strict best training score/earliest restart selection.
Both fit files were frozen before either truth/suffix comparison. All restarts
complete within the600s between-restart safety, with no native timeout/retry.
The global relabelling is equivalent, not a second independent source or a
negative statistical control. One independent source success does not establish
general recovery for English, shuffled homophony or the actual puzzle.

Each selected decoder agrees with the generated map on EVERY observed raw
glyph in the complete synthetic messages. Original map81/83 entries match;
conjugate80/83. There are exactly3raw labels absent from both prefix and full
sample. Every incorrect entry is among them. Both selected training scores
equal the true-map score. These perfect text results do not identify absent
glyph assignments or the encoder's bag state.

Post-evaluation diagnostic, explicitly NOT a gate repair:
even supplying the TRUE generated letter map and then fixing the smallest
prefix-admissible phase produces32suffix violations. The prefix does not
uniquely identify all phases, so that arbitrary phase selection can reject
a correct decoder. A tiny counterexample is pool{0,1}, prefix[0]: phases0and1
both fit. Full[0,0,1] requires phase1; arbitrarily choosing0fails.
All true-map full phase domains remain nonempty as required by construction.

The selected maps also have empty full phase domains in some pools because
their frozen assignments of never-observed glyphs alter pool sizes. Thus this
is not merely a harmless phase reindexing or a verified full encoder key.
No alternative phase/key was selected, no fitting rerun, no actual fit launched,
and the strict failed gate remains unchanged. A prospective experiment can
separately calibrate observed-character recovery and report encoder-state
identifiability; it must use freshly frozen validation, not rename this gate.

Independent audit imports neither engine, worker nor producer. Scalar Counter
LM checks all48saved initial/best/final maps, every saved score, selection,
exact pool validity, initializers, generated physical bag draws2072cells,
RNG/source/key/model/input/runtime bindings.1024small map/stream bag checks
and ALL256short-trace moves, trial/current states, scores, temperatures and
Metropolis decisions agree. Trace attempts152/56/48; outcomes19noops,
95hard rejects,77Metropolis rejects,65acceptances. Three damaged fitted
artifacts are rejected. This does NOT replay all4million compiled proposals.
The independent post-fit checker uses direct block segmentation instead of
the occurrence/block-index predicate, reproduces both phase diagnostics,
checks the tiny counterexample and rejects3damaged diagnostic artifacts.

Sole actual corpus remains data/corpus.json/full1036 unchanged. Its values
were used only for full shape/integrity, never to fit this experiment. Search
uses synthetic full[0:floor(2*n/3))688; original348suffix cells are absent from
worker NPZ inputs. All positions are zero-based/header-inclusive/half-open;
projected bag positions/initial partial lengths are separate named coordinates.
No public-source fetch, external code/game execution, creator contact or solution.

Main commands use uv run --no-project --with numpy==2.5.4 --with numba==0.68.1
python -X utf8 -B followed by prepare.py, check.py --preflight, run.py, check.py.
Post-fit diagnostic scripts and registration use stdlib Python. Baseline
python -B verify.py is required after ledger registration.

| Artifact | SHA256 |
|---|---|
| PROTOCOL.md | 0737e2f8c86ea8dbf1dd1ee9e81a7c16e43342c7a9637c59cb2e0dab1255d450 |
| prepare.py | deae294c2ffe6efd9336f3db59e6fc6da9613616c73d9b6e1a2fd03e1b0388ae |
| engine.py | 4235481daaa9e0d71e92d92f1d18bc4853687eed29601377422518967664ad6e |
| worker.py | aefcc2236f145f426f10ace5061fb742f99f6de756c7fd0ff8cabd36a450c523 |
| run.py | 5b20f684f8efd5e441e52634dc4299c733eb31034e8d3c944aff0301c586512c |
| inputs.json | c1c94b8204e753ae9a02043806527eb657b1b7537d70ff0a2819441f3cb8ddac |
| model.npz | 059f90b49965d8b4cca8e8e3909a37668441c73df018d8883b3987c56e0c652b |
| trace.npz | e9f3d3403d4d4c8798bb1658b6aafdffb23e0ff8cccd2984c59bb6aa1d01f640 |
| preflight_audit.json | 705cf39522ee71c6be002d82f2d6bf8c8ef326c16b2688159cdae19503bd58e4 |
| report.json | 23011a20e6301b3e2c26ad338590ef279bee262f4eb3fd45e58cf60f6dcd66f7 |
| check.py | ede7efef0c682b41ffe5d6ebe03fbf3af848cea930f037f2fcb1738441184aa2 |
| audit.json | 42bc172d819026a7fd362f77615d436a06bf613fb45e59ef4dc23811a6e6189b |
| phase_diagnostic.py | ef76ec3d5c993a87f27ce38aafa347095be4ed476011f19c73e25cd030a59e2f |
| phase_diagnostic.json | 901719f2e1341b7cc3b6bac95ee24e1899c3e0f78f3f3ad213a8abfde5538eb1 |
| phase_diagnostic_check.py | 8a940c889a0d357bcb440dac748c703732f7ef5b3064f2326b9658e56d7a769c |
| phase_diagnostic_audit.json | 0b73081d108b9c920f386812237ccd74d30fc8bef3b277f95a93c02b8ea3613d |
| data/corpus.json | 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276 |
