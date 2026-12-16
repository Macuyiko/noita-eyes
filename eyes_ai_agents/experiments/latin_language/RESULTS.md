# N18 — Latin static-map recovery: no plaintext lead

**No meaningful plaintext recovered. Latin with spaces passes cross-author
recovery calibration, but the frozen target output is incoherent and beats
only 8/16 controls. Letters-only calibration fails; no target fit exists for
that mode. Neither outcome excludes Latin or the static-map cipher family.**

## Frozen model and evidence boundary

This tests the unchanged N06 direct map from each raw symbol 0..82 to one
character, using a new Latin resource model. It adds no state, header exception,
crib, or substitution layer to N17. Latin is an alchemical-context hypothesis,
not an established language or author clue.

The CLTK Latin Library mirror is pinned at commit
`76229acaf02efd1964ac32009408a90b6f279758`. Four complete Caesar/Cicero files
train the character model; Ovid books 1/2 are calibration-only, at frozen
normalized offsets 3000/6000. All eight resource files, including README and
public-domain-mark license, have cached bytes, URL receipts, SHA-256 and checked
Git-blob SHA-1 values. Small excerpts confirm actual Latin, not translations.
The source is not evidence of Noita plaintext identity or historical authorship.

All 1,036 symbols in `data/corpus.json` are included, including first symbols.
Coordinates are zero-based, header-inclusive, half-open. Each panel's first
floor(2*n/3) cells train the map: 688 training and 348 suffix characters total.
Every fit gets 8 restarts x 250,000 proposals; selection uses training score
only. Sources, normalizers, language score, seeds and budgets were frozen in
`PROTOCOL.md` before fitting. All target data were previously exposed; this is
retrospective evaluation, not blind historical prediction.

## Recovery gates and target result

Both plants per mode must achieve at least 90% character accuracy on training
and frozen suffix, beat constants, and pass language-score sanity checks.

| Mode | Ovid plant | Training accuracy | Suffix accuracy | Gate |
|---|---:|---:|---:|---|
| Latin + space | 0 | 99.13% | 98.56% | pass |
| Latin + space | 1 | 96.95% | 97.13% | pass |
| Latin letters | 0 | 63.81% | 59.48% | fail |
| Latin letters | 1 | 92.44% | 87.36% | fail |

Latin-space target training score is -1880.737363; frozen suffix score is
-1676.805604 (-4.818407 per character). It beats **8 of 16** controls, not all
16. Its suffix is also **363.670893 below** the best constant baseline under
this scorer. These facts do not meet the frozen generalization criterion.

All nine full-panel outputs were inspected; none yields coherent connected
Latin. The E1 output, without repairs or alternate keys, is:

```text
 eittas in retitur id autili uus itiatur et sta suarii ac du eua iessmiasissst aia  nu cer ndetaeat
```

Isolated forms such as `de idea cum si` in other panels are not a plaintext
lead. All complete frozen texts remain in `results/latin_language.json`.
No new key, language variant, source, extra restart or alphabet layer was tried
to repair these evaluated outputs. Failed letters-only gates remain capability
UNKNOWN; they did not authorize target/control fitting.

## Stronger controls and independent audit

The 16 controls preserve all 534 N15-pinned motif/copy cells, every within-panel
equality pattern, no doubles, full alphabet, and each labeled per-panel training
and suffix histogram. Nonfixed labels are permuted only within equal split-count
buckets. Each control changes 215–249 cells and is not equivalent to one global
renaming. Fixed-key monogram scores are invariant by construction; contextual
Markov scores are not. These are conditional sensitivity comparisons, not
discovery p-values; overlapping contexts are not independent replications.

Pre-fit resource-length, scalar probability, score-cache/best-state and control
invariant checks passed. The independent checker imports no optimizer. It
rebuilds Latin counts and plants, reconstructs the N15 mask, regenerates all
controls, checks resource/code/key hashes, frozen text and scalar scores,
training-only selection records, budgets, constants, accuracies and admission
decisions. All **21 fits / 168 restart records / 42 million recorded proposals**
are covered; this is not an exhaustive proof that heuristic optimization found
the best map. No timeouts occurred. The report remains byte-for-byte unchanged
after evaluation, including its original pending-audit status string; the
separate audit report records completion.

## Reproduce

```text
uv run --no-project python -B experiments/latin_language/prepare.py
uv run --no-project --with numba python -B experiments/latin_language/test_engine.py
uv run --no-project --with numba python -B experiments/latin_language/run.py
uv run --no-project --with numpy python -B experiments/latin_language/check.py
uv run --no-project python -B verify.py
```

- Results SHA-256:
  `f5053dd18b0d26869ed3b238de8f46022be4d45c9f6311576724a373465dd296`.
- Independent audit SHA-256:
  `5aa0b1be353b4a4a642a1cc3b2552b32edff93ab2590fdf830ace3faeba73fba`.
- Target frozen map SHA-256:
  `bec07fb1bca243b9cf0ec02ebf8d93eb5d0ebf3f06b68730bc0e8d5b2ebeb393`.

Passing the audit or baseline verifier does not solve the puzzle. The complete
mechanism, historical key, meaningful full-corpus plaintext and independently
distinguishing evidence remain unrecovered; the solving goal stays unfinished.
