# N28 — coupled self-modifying alphabets: no plaintext lead

**No meaningful plaintext recovered.** All8fresh synthetic recoveries pass,
but the four frozen target modes beat only7/16,7/16,15/16and15/16controls.
All36complete target-panel outputs were inspected; none is coherent complete
English/Finnish text. This is not a recovered historical mechanism/key or an
exclusion of Chaocipher with arbitrary initial cipher alphabets.

## Source and frozen adaptation

Moshe Rubin's2010primary algorithm paper and published26letter example were
cached/read as mechanics references, not Noita authoring evidence. The paper's
code appendix was never executed. Our independent list and position-array
implementations reproduce its example exactly:

```text
LEFT:  HXUCZVAMDSLKPEFJRIGTWOBNYQ
RIGHT: PTLNBQDEOYSFAVZKGJRIHWXUMC
PLAIN: WELLDONEISBETTERTHANWELLSAID
CIPHER:OAHQHCNYNXTSZJRRHJBYHQKSOUJY
```

Freeze ONE83symbol adaptation, with both initial lists numeric0..82 at each
panel start. Locate raw c in left at index r and emit right[r]. Rotate both
lists left by r; move left's index1to index41; rotate right one additional
position left and move its index2to index41. Decode with one shared83entry
character map F. All first symbols are ordinary encoded symbols, included in
the model. No header/IV exception, crib, alphabet-order search, orientation,
insertion position or nadir variant is fitted.

Index41=floor(83/2)is a predeclared odd-alphabet adaptation, NOT part of
Byrne's original26letter system. Initial LEFT numeric order is an unverified
restriction. Nothing here tests or excludes arbitrary-key Chaocipher.

Initial RIGHT label order, by contrast, is a gauge with an unconstrained F:
for any permutation tau of right labels, position-based updates commute with
tau, so every emitted code xbecomes tau(x). Taking F_new(tau(x))=F_old(x)
preserves every decoded character. This holds inductively at every state and
was checked on100full streams. It does not remove the left-order restriction.

## Data, split and recovery

The sole analysis input remains all1,036canonical cells in `data/corpus.json`,
SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Coordinates are zero-based, header-inclusive, half-open. Both moving states
cross scoring boundaries unchanged. Fit688training cells (first floor(2*n/3)
per panel), select the highest-training-score F, freeze it, then score348suffix
cells. All Noita values were previously exposed: retrospective, not blind.

All4unchanged N06language-sanity gates pass. Full1,036character passages at
fixed offsets16,500/19,500 in each resource's final20%are available; no source
text/key/seed was replaced or truncated. Resource normalization modes can
share words and are not independent source replications.

All8plants visit83RAW labels on their first carrier draw. Minimum2code
carriers per occurring character allow excluding the one code currently
aligned with the previous raw value. Thus plants have no raw doubles, but
the coupled-wheel codec alone does NOT guarantee that property. Observed code
counts in mode/plant order are81,83,81,81,82,83,83,82. Unused carriers may remain
unlearned; character accuracy is not exact recovery of the entire83entry F.

| Mode | Plant0 train/suffix accuracy | Plant1 train/suffix accuracy |
|---|---|---|
| English + space | 100.00% / 99.71% | 100.00% / 99.14% |
| English letters | 100.00% / 99.71% | 99.56% / 97.99% |
| Finnish + space | 98.26% / 95.40% | 96.95% / 97.41% |
| Finnish letters | 94.77% / 92.82% | 97.97% / 98.85% |

Every plant exceeds90%on both splits and beats constant baselines, admitting
all4modes. These gates establish capability only for the frozen numeric-left
model and source passages, not arbitrary initial keys or historical meaning.

## Matched controls and target outputs

The16global raw-label permutations preserve all literal copies, equality/
isomorph patterns, lengths, histogram shapes, full alphabet and no doubles.
They are applied BEFORE the codec with the same numeric initial wheels. Each
changes1,017–1,027derived cells; all83original code labels have inconsistent
images, so none is equivalent to a global code renaming. No control was
resampled. These are retrospective numeric-initial-order sensitivities, not
p-values; overlapping/copy windows are not independent replications.

| Mode | Training score | Frozen suffix score | Suffix constant margin | Controls strictly beaten |
|---|---:|---:|---:|---:|
| English + space | -2064.129 | -1746.893 | -39.247 | 7/16 |
| English letters | -1851.642 | -1426.281 | +148.140 | 7/16 |
| Finnish + space | -1921.731 | -1450.365 | +1248.497 | 15/16 |
| Finnish letters | -1694.438 | -1233.836 | +489.148 | 15/16 |

Higher scores are better within a mode; different language model scores are
not directly comparable. English-space even loses to its suffix constant
baseline. No mode beats ALL16controls, and none supplies coherent complete
meaning. All9complete texts per mode are retained at
`modes.<mode>.real.frozen_text` in `results/coupled_alphabets.json`.
Fragments/repeated beginnings were not promoted to cribs or interpretations.
No insertion/nadir/cipher-order/header/orientation variant was added afterward.

Frozen target character-map SHA-256 values:

| Mode | Key hash |
|---|---|
| English + space | `4fe6f928b25d0c9af959c9a5d61dfba1180573ad8c69ef5d23b6e67deb1023ad` |
| English letters | `3f230460062b6a675fd3d26ac958423a4bc00880ab333224f19b64a02632f31d` |
| Finnish + space | `56c1e0330d5897d148bba43f64dacf4617ba18261bd6ab79351254be3fc38a77` |
| Finnish letters | `ddfa2ef8f82128d0f58151247a121e6ef2257999a9bf77f83e77eea8f1364180` |

Nominal map costs83log2(L)are394.66,390.14,407.27and403.21bits, excluding
source/carrier/adaptation/model-selection costs. These hashes identify fitted
artifacts, not historical keys.

## Budget, independent audit and reproduction

Exactly76fits complete as HEURISTIC_CANDIDATE:8plants,4targets and64controls.
Each has8restarts of250,000proposals, totaling608restart records and152million
proposals. No timeout, extra seed, changed budget or suffix-based selection.
The fixed N06objective/proposal mix/temperature schedule is unchanged.

Pre-fit checks pass the published26letter vector,100full1,036cell list-versus-
position-array codec/inverse/reset/prefix/right-label-gauge checks, all8source/
carrier replay checks,16control non-equivalences and unchanged N06score/cache
tests. No Noita fitting was performed by those checks.

The independent checker imports no optimizer. It tracks glyph-to-position
arrays using explicit index transformations rather than rotate/pop/insert
lists, regenerates all plant/source/control data, and checks hashes. The scalar
Counter scorer recomputes frozen complete text, both split scores, constants,
plant accuracies, seeds/restart proposal counts, highest-training selection,
admission and every control rank. All checks pass. It verifies frozen reported
keys/scores, not each optimizer proposal or historical construction/meaning.

```text
uv run --no-project python -B experiments/coupled_alphabets/prepare.py
uv run --no-project --with numba python -B experiments/coupled_alphabets/test_engine.py
uv run --no-project --with numba python -B experiments/homophonic_language/test_scores.py
uv run --no-project --with numba python -B experiments/coupled_alphabets/run.py
uv run --no-project --with numpy python -B experiments/coupled_alphabets/check.py
uv run --no-project python -B verify.py
```

The runner refuses to overwrite an existing report. Original reports remain
unchanged, with input/code/protocol/resource/model/plant/control/key hashes:

- Derived target-code SHA-256:
  `15e8331a9371fb0dab457a12f9a5f5a6b9cb4e7ab2f4fc775ae186ac10c377f1`.
- Original report SHA-256:
  `6128f05fa3867a938502787d1b83d55afe18bdc0cf13fdf855d88cf120c8853a`.
- Independent audit SHA-256:
  `412c0ddc7292fdd1e24664bdefb4cc5fc03427589e86b4ede381f5c4fffd3d50`.
- Cached primary PDF SHA-256:
  `6f86f102658725916541352ee983794c9639d70cf7adef7c522da79010158d01`.

After reviewed ledgerN28and ledger-only manifest hash updates, `verify.py`
passes14tests/24hash-pinned files/42scoped ledger entries. This verifies the
baseline, not decryption or historical authorship.

## Actual-goal audit

| Required deliverable | Actual evidence |
|---|---|
| Complete historical mechanism/key and all9meaningful decoded panels | Fitted complete text only, no meaningful complete decode or evidenced historical wheel. NOT ACHIEVED. |
| Independently supported plaintext meaning | All36outputs inspected; no coherent complete interpretation or independent meaning evidence. NOT ACHIEVED. |
| Independent solution replay and distinguishing frozen predictions | Codec/scalar audit passes, but no solution candidate or all-control lead. Solution validation remains pending. NOT ACHIEVED. |

The puzzle remains unsolved and the full goal stays active. This finished
bounded experiment is neither a cipher/language exclusion nor an overall
blocker. New work needs independently justified construction/recovery evidence,
not more initial-wheel/nadir/orientation variants to rescue this result.
