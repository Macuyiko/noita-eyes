# N26 — restored-alphabet previous omission: no meaningful plaintext

**No complete plaintext recovered.** All8fresh synthetic recoveries pass;
English-letters target scores beat16/16controls, but all36complete target-panel
outputs are incoherent. English-space, Finnish-space and Finnish-letters beat
15/16,10/16and7/16controls. The first-place score alone is not a plaintext lead,
historical key recovery or cipher identification. No family/language exclusion
follows from this heuristic result.

## Frozen model and distinction

At the first position use the full numeric0..82alphabet. Thereafter restore
that alphabet, omit ONLY the previous output, and emit the rank of the current
output in the remaining sorted list:

```text
code_0 = raw_0
code_i = raw_i - int(raw_i > raw_(i-1)), i>0
plain_i = F(code_i)
```

One shared83entry F is fitted. No accumulated deletion, arbitrary alphabet
order, header/IV exception, parity, coefficient, alignment or crib is fitted.
This is one-symbol memory, unlike N07's persistent decks; it is order-based,
not N25's modular sum or N07's modular difference. The forward operation itself
guarantees no adjacent raw doubles; it needs no rejection of carrier choices.
That structural compatibility is not evidence that Noita uses this encoder.

All1,036canonical cells are loaded unchanged from `data/corpus.json`; positions
are zero-based, header-inclusive, half-open. First symbols are encoded ordinary
characters. Previous raw output crosses the scoring boundary. Training uses
688cells (first floor(2*n/3)per panel); the highest-training-score map is frozen
before348suffix cells are scored. All Noita data were previously exposed, so
this is retrospective cross-validation, not blind prediction.

Historical retrieval was limited to the old mechanism inventory's encoder-side
no-repeat entry and its surrounding list. Its assertions about other models,
window equalities or W1periodicity were not adopted. It provided neither this
recipe nor Noita plaintext. The old workspace is not an executable dependency.

## Calibration

All4unchanged N06language-sanity gates pass. All8fixed full-length passages at
offsets10,500/13,500 in the resources' final20%are available; no text/key/seed
was replaced. All plants use82usable codes0..81, visit all83raw labels on the
first carrier draw, and happen to observe all82usable code labels. Adjacent
doubles are impossible by construction. No special repeated-plaintext-letter
or singleton-carrier repair is needed.

| Mode | Plant0 train/suffix accuracy | Plant1 train/suffix accuracy |
|---|---|---|
| English + space | 100.00% / 100.00% | 100.00% / 99.71% |
| English letters | 99.85% / 99.71% | 99.85% / 99.71% |
| Finnish + space | 99.85% / 100.00% | 99.13% / 98.85% |
| Finnish letters | 99.13% / 98.85% | 100.00% / 100.00% |

Every plant beats constants on both splits and exceeds90%accuracy, admitting
all4modes. Language resources were previously exposed; normalized modes can
share words, and the plants are not independent source replications. Map
entry82is unused in the plants and absent from target training; these results
do not establish an exact full83entry key. Mechanical tests separately cover
the legal first-symbol code82case.

## Target and controls

The16shared global raw-label permutations preserve all literal copies,
equality/isomorph patterns, lengths, histogram shapes, full raw alphabet and
no-double property. They are applied BEFORE the codec. Each changes1,009–1,036
derived cells;76–82original code labels have inconsistent images. None is
equivalent to a global derived-code renaming; no control was resampled.

All76fits complete as HEURISTIC_CANDIDATE without timeout:8plants,4targets and
64controls. Every fit uses8x250,000proposals, totaling608restart records and
152,000,000proposals. Objective, temperatures, seeds, proposals, selection and
safety limit are the frozen N06settings. No suffix-based key selection or
post-evaluation omission/order/reset/memory-length variant was tried.

| Mode | Training score | Frozen suffix score | Suffix constant margin | Controls strictly beaten |
|---|---:|---:|---:|---:|
| English + space | -2030.770 | -1679.832 | +27.814 | 15/16 |
| English letters | -1774.992 | -1329.756 | +244.664 | 16/16 |
| Finnish + space | -1858.125 | -1557.536 | +1141.325 | 10/16 |
| Finnish letters | -1668.016 | -1333.709 | +389.275 | 7/16 |

Higher is better within one mode. Scores between different language models
are not directly comparable. These retrospective numeric-structure ranks are
not p-values, and overlapping/literal-copy windows are not replications.

All9complete outputs per mode were inspected, preserved at
`modes.<mode>.real.frozen_text` in `results/previous_omission.json`. None supplies
coherent complete English/Finnish meaning. Language-like fragments and repeated
openings do not meet that requirement, including in the16/16English-letter
case. No fragment was promoted to a crib, no output repaired, and no score
rank relabeled as recovered plaintext.

Frozen target map hashes:

| Mode | SHA-256 |
|---|---|
| English + space | `2493f78847918d95aaf20b326f7cea7aaad715608d5bce04f2762ef4efbfa36b` |
| English letters | `b51481f513e87e1d64efc24c23ee0e27e99c83bd584d86f22a460e0cf6fd39f1` |
| Finnish + space | `7206518c92b6a9f90d07f08a131458e3ceeea462a249f4c2bedf60257b987c3b` |
| Finnish letters | `0f1b4036ea12907ecea5903a421cdfbcec9a662fbd39663b44eee30070333f2c` |

Nominal83log2(L)map costs are394.66,390.14,407.27and403.21bits respectively,
before source/carrier/model-selection costs. A fitted hash identifies an
artifact, not an evidenced historical key.

## Independent verification and reproduction

Pre-fit checks pass105tiny exhaustive no-double sequences,100full-sized random
arithmetic/list-deletion/inverse/reset/prefix replays and83invalid-double
negative cases. Exact partition tests distinguish the model from raw/difference/
sum maps and persistent N07deck histories. All16actual controls and8resource/
carrier preflights pass.

The independent checker imports no optimizer. It physically rebuilds the
numeric list and deletes the previous output for each emission, regenerates
source passages/plants/raw controls and checks all input/model/key/code hashes.
The unchanged scalar Counter scorer verifies frozen complete text, both scores,
constant margins, planted accuracies, seeds/restart proposal records, highest-
training-score selection, admission and every control rank. All checks pass.
It does not independently replay every optimizer proposal or establish
authorship/meaning, and is not validation of a recovered Noita solution.

```text
uv run --no-project --with numba python -B experiments/previous_omission/test_engine.py
uv run --no-project --with numba python -B experiments/previous_omission/run.py
uv run --no-project --with numpy python -B experiments/previous_omission/check.py
uv run --no-project python -B verify.py
```

The runner refuses to overwrite an existing report. Original result and audit
reports are preserved, including all frozen keys/text, code/resource/protocol/
optimizer hashes and coordinates:

- Corpus SHA-256:
  `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
- Derived target-code SHA-256:
  `ab9702cac851a9736973b672e095c7cb5d583d35a53ef377904b581ca323d936`.
- Original report SHA-256:
  `586352a29fabc2feb6d5700c7daa8573a028217db784779d23d95da50542c070`.
- Independent audit SHA-256:
  `bde9a1966d512e454116cfdbfef89c37a9d1524c1f459fc382459ad585998173`.

After the reviewed N26ledger addition and ledger-only manifest update,
`verify.py` passes14tests/24pinned files/40scoped ledger entries. The unchanged
N06score/cache tests also pass. These checks do not verify a decryption.

## Actual-goal audit

| Required deliverable | Actual evidence |
|---|---|
| Complete historical mechanism/key and all9meaningful decoded panels | Only fitted full-sized maps/text; meaningful complete plaintext absent. NOT ACHIEVED. |
| Independently supported meaning, not fitted fragments/cribs | All36outputs inspected; no coherent complete interpretation or independent meaning evidence. NOT ACHIEVED. |
| Independent solution replay and distinguishing frozen predictions | Experiment replay/audit passes; one first-place score but no solution candidate. Solution validation remains pending. NOT ACHIEVED. |

The puzzle remains unsolved; the full solving objective stays active. This
finished experiment is neither a substitute goal nor an overall blocker. New
work requires independent construction evidence or a separately justified
recovery model/method, not more omission/order/reset variants of this result.
