# N25 — fixed variant-Beaufort feedback: no plaintext lead

**All eight planted recoveries pass, but none of the four frozen target fits
is a plaintext lead.** Target suffix scores beat only7/16,6/16,6/16and7/16
matched controls. All36complete target-panel outputs were inspected; none
provides coherent complete English or Finnish text. No historical mechanism,
key, language or meaningful plaintext is recovered. This heuristic outcome
does not exclude a cipher family or language.

## Frozen hypothesis and evaluation

The single recipe is:

```text
code_i = (current_raw_i + previous_raw) mod83
plaintext_i = F(code_i)
previous_raw initially0 in each panel
```

F is one shared83entry character map. Every first symbol is included. No
unknown ciphertext alphabet, coefficient, phase, header/IV exception, crib or
extra key layer was searched. The classical teaching reference motivates the
variant-Beaufort sign orientation; it is not Noita construction evidence.
Standard Beaufort feedback would give a negative difference and was not tested
as an additional variant. N07/N17/N21/N23/N24reports remain unchanged.

The sole analysis input is all1,036symbols in `data/corpus.json`, SHA-256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Positions are zero-based, header-inclusive, half-open. Train on the first
floor(2*n/3)cells of each panel,688total; freeze the highest-training-score
map before evaluating348suffix cells. Feedback is not reset at the scoring
boundary. All target values were previously exposed: this is retrospective
cross-validation, not blind discovery.

The unchanged N06English/Finnish space/letter models use the first70%of pinned
resources. Calibration passages use offsets1,500/4,500 in the final20%band.
Resources were previously exposed, and normalization modes can share words;
they are not independent source replications. Both passages are full length
in every mode; none was truncated or replaced.

## Recovery gates

All four language-sanity tests pass. All eight plants are available on their
first carrier draw, visit83raw labels and have no adjacent raw doubles. Plants
allocate at least two code carriers per occurring character, excluding the
one code that would repeat the previous raw label after the first position.
This is a synthetic carrier policy, not an observed Noita encoder. The recipe
alone does not explain the no-double observation.

| Mode | Plant0 train/suffix accuracy | Plant1 train/suffix accuracy | Observed code counts |
|---|---|---|---|
| English + space | 100.00% / 100.00% | 100.00% / 99.71% | 81,81 |
| English letters | 100.00% / 99.43% | 99.71% / 99.14% | 81,80 |
| Finnish + space | 98.84% / 96.55% | 99.85% / 98.56% | 83,82 |
| Finnish letters | 96.22% / 92.82% | 99.85% / 99.71% | 81,82 |

Every plant meets the frozen>=90%training/suffix and positive constant-margin
requirements. Thus all modes are admitted. Unused/suffix-only carrier entries
can remain unlearned; these character accuracies do not establish full83entry
key recovery.

## Target and matched-control results

All16controls globally permute raw labels while fixing0, preserving every
literal copy, equality/isomorph pattern, panel length, histogram shape, full
raw alphabet and no-double property. They are applied BEFORE the sum codec.
Each changes1,016–1,030derived cells, and every one of83observed original code
labels has inconsistent images: none is merely a global derived-code renaming.
No control was resampled. Scalar multiplication fixing0 remains a mathematical
invariance; these actual nonlinear draws are not in that invariance class.

| Mode | Target train score | Frozen suffix score | Suffix constant margin | Controls strictly beaten |
|---|---:|---:|---:|---:|
| English + space | -2052.645 | -1743.823 | -36.177 | 7/16 |
| English letters | -1793.453 | -1436.033 | +138.387 | 6/16 |
| Finnish + space | -1851.863 | -1543.861 | +1155.000 | 6/16 |
| Finnish letters | -1663.532 | -1325.344 | +397.640 | 7/16 |

Higher scores are better within a mode; scores across different language
models are not directly comparable. The English-space suffix fit even loses
to its best constant baseline. None meets the requirement of beating ALL16
controls. These are numeric-structure sensitivities, not p-values; repeated
windows are not independent replications.

All nine complete outputs in each admitted mode are preserved in
`results/variant_feedback.json`, at `modes.<mode>.real.frozen_text`. Inspection
of all36outputs finds fragments and n-gram-like strings, not coherent complete
messages. Shared openings inherit ciphertext structure and do not establish
shared plaintext or supply an independently supported interpretation. No
fragment was selected as a crib, no post-evaluation refit was made, and no
model exception was added.

Frozen target map SHA-256 values:

| Mode | Key hash |
|---|---|
| English + space | `20bcfd828d2a260b05edd80e12e39716eb3a791b53c98e6444d3d069ed14e933` |
| English letters | `d88d02d7bc2b11b7f46ab1e38956d1a30ae604999db7cb96f0ff61259d6e2aa6` |
| Finnish + space | `b8cd7a2a84b33f812eb572dd792868e9645003c396f22f2eb25c8b27ec7d11a1` |
| Finnish letters | `05b3f6033964c5b0b5cad6cb45dadea72ae75da8bc88369f149c6c086da2fcd2` |

The target derived-code hash is
`853e41354757a3b37c118615b29cb501d0b8151713b364f32c0853233d7a70c9`.
Nominal map costs83log2(L)are394.66,390.14,407.27and403.21bits respectively,
before source/carrier/model-selection costs. These fitted map hashes identify
replay artifacts, not recovered historical keys.

## Budget and independent audit

Exactly76fits completed:8plants,4targets and64controls. Each used8restarts
of250,000proposals, for608restart records and152,000,000proposals. All report
HEURISTIC_CANDIDATE; none timed out or skipped. The600second safety limit was
not reached. Seeds, objective, selection and budgets match the protocol; no
replacement seed, passage, optimizer setting or feedback recipe was tried.

The independent checker imports no optimizer. It constructs a rotated83x83
tableau and inverse row lookups, regenerates source passages/carriers/raw
controls, and checks input/key/code/resource hashes. The scalar Counter model
recomputes frozen complete text, training/suffix scores, constant baselines,
planted accuracies, seeds, restart proposal counts, map selection, admission
and all control comparisons. The audit passes for every mode. It verifies
reported frozen keys and scores, not every optimizer proposal or historical
authorship, and is not the still-pending independent validation of a solution.

Pre-fit checks also pass the teaching example,100full-sized arithmetic/tableau/
inverse/reset/prefix checks,16control nondegeneracy checks, all8independent
source/carrier replays and the unchanged N06score/cache tests.

## Evidence and reproduction

```text
uv run --no-project --with numba python -B experiments/variant_feedback/test_engine.py
uv run --no-project --with numba python -B experiments/homophonic_language/test_scores.py
uv run --no-project --with numba python -B experiments/variant_feedback/run.py
uv run --no-project --with numpy python -B experiments/variant_feedback/check.py
uv run --no-project python -B verify.py
```

- Original fit report SHA-256:
  `4f17862ac40be7e883e5272abaa1b4733d9a0d5511d64526c39046cb1172ea2a`.
- Independent audit SHA-256:
  `8cfd70fefa70f024ecba8e6db8308482569b9d202b7ec5690cb1bb379bcd032b`.
- Cached teaching PDF SHA-256:
  `72210ca4c7e2e0b66fed22eb6e04ee74002c50ab1c64bd47a46c7a698ec09a89`.

The original reports are preserved unchanged. Protocol/code/source/normalized
model/plant/control hashes are recorded in them. Baseline verification checks
integrity and regression scope, not decryption.

After the reviewed N25ledger addition and ledger-only manifest hash update,
`verify.py` passes14tests,24hash-pinned files and39scoped ledger entries.

## Audit against the actual solving objective

| Required deliverable | Evidence/outcome |
|---|---|
| Complete mechanism/key decoding all nine panels | Full-sized fitted outputs exist, but no evidenced historical mechanism/key or meaningful complete decode is recovered. NOT ACHIEVED. |
| Independently supported plaintext meaning | All36target outputs inspected; no coherent complete text or independent meaning evidence. NOT ACHIEVED. |
| Independently checked solution replay and distinguishing predictions | Experimental codec/scalar audit passes, but no solution candidate and no first-place frozen control comparison. Solution validation remains pending. NOT ACHIEVED. |

N25 is finished, not the solving goal. This scoped non-recovery is not an
overall blocker; it supplies no justification for a broader family ban or
post-hoc sign/header/coefficient variants.
