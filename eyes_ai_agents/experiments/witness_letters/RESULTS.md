# N34 — frozen26-operation witness yields no meaningful English plaintext

**All8letter-recovery calibrations pass, but the actual B03candidate's full
outputs are incoherent.** Its frozen suffix score is below all16conditional
controls. A post-evaluation audit finds a major support mismatch: three target
rows absent in training account for72suffix cells, whereas no control has
untrained rows. The rank is therefore NOTa covariate-matched negative test of
the historical mechanism. No candidate/key was retuned to repair this.

The original full-corpus mechanical fit remains compatible, not established.
No meaningful plaintext, historical key, language or general deck exclusion is
claimed. The full solving goal remains active.

## Provenance and unchanged model

`evidence/full_fit.json` matches archived `first_26_verified.json` byte for
byte, SHA256:
`b6f3b1c950d62f5523f3394a20126da6fe248b419c5407555946c5edde641932`.
Its exact26permutations and identity reset are frozen. At every position,
select the operation whose head is the required card's current deck position,
apply the position permutation, then emit the top card. Independent inverse-
position decoding and forward replay reproduce all1,036canonical cells and
the retained selectors. No mechanical key fit or completion occurs.

`SOURCE_AUDIT.md` records the read-only provenance inspection. The relevant old
pasted-table verifier validates permutations, derives selectors and checks
replay; it does not authenticate authorship or recover letters. The retained
clipboard digest IS present:
`513ff22bf0bcb5822e3f8cc28463e03f82515e304240f9f426ff4d2daa1cb216`.
The initial planning note about a missing clipboard receipt was corrected
before fitting. Original pasted bytes, authenticated community source,
construction procedure and prior crib/selection history remain unresolved.
The entire ciphertext was already used by this witness; no untouched
historical-key prediction can be created by splitting its decoded selectors.

The sole additional hypothesis is ONEbijection from26selector IDs to English
lettersa-z. No space, header, language, homophone, operation or deck variants
were added after evaluation. It is a conditional letter-map test, not unknown-
GAKkey recovery or a test of every possible interpretation of this witness.

## Data, scorer and frozen evaluation

All9panels/1,036symbols are loaded from `data/corpus.json`, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Coordinates are zero-based/header-inclusive/half-open. First floor(2*n/3)
selectors per panel fit the map:688training and348suffix characters. Freeze
the best training-only assignment before evaluating every suffix/full panel.
All target data and its fitted mechanical key were previously exposed, so this
is retrospective/post-selection evaluation, NOTblind historical decryption.

Use the pinned N06English-letter resource and small language builder. Cached
Gutenberg1661SHA256:
`922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0`.
Normalized source SHA256:
`3129f385ed04c06417b0357ea4305df1d6c16bf21c095581446278d2507d1331`.
First302,023characters train the order3backoff Markov model plus monogram KL
penalty; model hash:
`9c1d7dd7a1940577214f599c1739480704e170f4383e36df09b2c881c92baad0`.
Independent source normalization/counting/scalar scoring reproduces it.

## Calibration, budget and execution

Eight disjoint1,036character source passages at offsets
`302023+5000+7000*i`, outside language training. Each has26fresh random83-card
operations with distinct NONZEROheads and an identity reset, and a random
bijective letter-to-selector assignment. Nonzero heads forbid raw doubles.
Supply the mechanical key, derive selectors literally, then recover ONLYthe
unknown letter map. No seed/passage/key was replaced; all8raw plants visit
every label0..82.

| Plant | Training character accuracy | Frozen suffix accuracy | >=90%both |
|---:|---:|---:|---|
| 0 | 100% | 100% | PASS |
| 1 | 100% | 100% | PASS |
| 2 | 99.85% | 100% | PASS |
| 3 | 100% | 100% | PASS |
| 4 | 100% | 99.71% | PASS |
| 5 | 100% | 100% | PASS |
| 6 | 100% | 100% | PASS |
| 7 | 100% | 99.14% | PASS |

Each fit gets8restarts x250,000uniform distinct-selector swaps, temperature
15->0.5. Start0is frequency-ranked; others perturb it by12seeded swaps.
No suffix-based selection. All25fits complete all200restarts, exactly
50,000,000proposals, with no UNKNOWN/timeout. Aggregate measured fitting time
is1,413.13seconds. The600second safety is checked before restarts, not a hard
in-kernel interrupt. Proposal arrays are explicitly bounded and hashed.

Preflight passed before full fitting:64tiny mechanical/inverse roundtrips,
64unavailable-head negatives,100incident swap/cache versus scalar checks,
32short independent Metropolis replays,111-proposal exhaustion fixture,
16joint global-map/score invariances, source/model rebuild and all fixed
passage-length checks. Two earlier Numba compile failures (generator sum and
zipped array comprehension) are preserved in the protocol. Explicit loop
repairs preceded all full fits and did not change objective, seeds or budgets.

## Actual candidate and conditional controls

Target map SHA256:
`b21d235621a615fe46b9df9594df0f86a16077494064b4f81180c569be4e84d9`.

| Frozen score | Training688 | Suffix348 |
|---|---:|---:|
| Markov | -2588.880450 | -2426.607460 |
| Monogram prior | -94.940009 | -661.574581 |
| Total | -2683.820459 | -3088.182041 |
| Per character | -3.900902 | -8.874086 |

ALLnine full outputs were inspected. None is coherent connected English. For
example, the unchanged complete E1output is:

```text
achngwingwingtcsaotishotmsighmeanhogentdgrewdshfeldrnmfoldcupyflduypicfkpuyfbkplufypbuoaleqvjbfkyqv
```

Fragments like `wing` or `drew` are not a plaintext lead; their surrounding
complete texts are incoherent. All9full outputs remain in the original report.

The16controls independently rename selectors within each panel, preserving
EVERYwithin-panel equality pattern, overlap and histogram shape. Under the
corresponding panel-local row reindexing they replay the EXACTsame canonical
raw ciphertext/context values. Every replay is checked. This is conditional
specificity of a COMMONletter assignment to fixed global row IDs; it is NOTa
set of newly fitted shared mechanical keys or a generative null for the
original key's unknown full-corpus selection history.

Their frozen suffix totals range-2671.580122to-2305.447924; target beats0/16.
That descriptive rank must also carry the additional support caveat below.

## POST-evaluation support audit, no refits

`diagnose.py` only counts recorded selectors and regenerates the fixed
controls; it imports no fitter/scorer and performs no map selection or new
suffix evaluation. Independent Counter/direct-count calculations agree.

- Target selector rows23,24,25have ZEROtraining occurrences, but36,24,12suffix
  occurrences, respectively:72of348suffix cells in total.
- Their assigned letters are not identified by the training objective. At
  least3!=6permutations among those three map entries give identical training
  text/score. This is map non-identification, not a ciphertext/plaintext fact.
- Every control has all26rows represented in training. Panel-local renaming
  preserves within-panel structure but changes GLOBALprefix/suffix support.
- Target rows0..20occur41–45times each in the full corpus; late rows21..25
  occur37,36,36,24,12times. Most early rows are concentrated in training.
  This imbalance and covariate shift can affect the suffix score/rank.

Therefore the control rank is NOTmatched for this support covariate and must
not be used as clean evidence against a historical mechanism or all bijective
letter assignments. The primary observed result remains that the ACTUALfrozen
selected outputs are incoherent, under the one evaluated English hypothesis.
No alternate support-aware control, unseen-row assignment, full-corpus map,
new split or language/header variant was tried after seeing this failure.
The balance/timing does not authenticate how the old table was constructed.

## Independent audit and evidence

The checker imports no fitter/optimizer. It independently reconstructs source
counts and scalar scores, inverse-position and forward mechanical replay,
all fresh plant keys/maps/raw streams, every restart start/best/final map and
score, proposal schedule/count limits and training-only selection, frozen
suffix/full texts, all16control row reindexings and actual gate decisions.
It passes. It does NOTreplay every full-sized Metropolis trajectory or prove
heuristic optimality; small independent replay tests and the explicit bounded
loop support implementation/budget correctness. Provenance remains unresolved.

```text
uv run --no-project --with numpy --with numba python -B experiments/witness_letters/test_engine.py
uv run --no-project --with numpy --with numba python -B experiments/witness_letters/run.py
uv run --no-project --with numpy python -B experiments/witness_letters/check.py
uv run --no-project python -B experiments/witness_letters/diagnose.py
uv run --no-project python -B verify.py
```

Original result and diagnostic writers refuse to overwrite their outcomes.
The original pending-audit status is preserved; the separate audit records
validation rather than rewriting the evaluated report.

- Result SHA256:
  `83f15046f1b18f5cc8a05995cc6a1cea4d82e4da4e6e711c05231946c281efe7`.
- Independent audit SHA256:
  `24bfac8234cd36ec7c03ece1e73ca333815a70967d2070fa57063d8dd5b8b319`.
- POST-evaluation support diagnostic SHA256:
  `65085b57f1859b8c98414be5e93f3a330d4b9555f55c13913ac834545d7d31a6`.

After the reviewed ledgerN34addition and ledger-only manifest hash update,
`verify.py` passes14tests/24pinned files/48scoped ledger entries. The retained
mechanical key is byte-for-byte unchanged. This is baseline integrity, not
historical-key, plaintext or matched-control validation.

## Full solve audit

| Required deliverable | Evidence/status |
|---|---|
| Historical mechanism/key and meaningful complete9panel decoding | B03fits mechanically but is unauthenticated; tested letter map incoherent. NOT ACHIEVED. |
| Independently supported complete plaintext meaning | No coherent Noita text/language established. NOT ACHIEVED. |
| Independent solution replay/distinguishing frozen predictions | Calibration/replay audits pass, but historical key exposure and support/control limitations remain. NOT ACHIEVED. |

Park more alphabet/header/letter-map variants for this witness without new
independent provenance or construction/meaning evidence. This does not ban
other deck keys, languages or mechanisms; the full goal remains active.
