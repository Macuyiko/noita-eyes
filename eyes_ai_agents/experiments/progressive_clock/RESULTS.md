# N21 — fixed progressive alphabet: no recovered plaintext

**No complete meaningful plaintext recovered.** Three modes passed their
recovery gates, but none beat all controls or produced coherent complete panel
texts. English-with-spaces had one unavailable frozen carrier and was not
admitted to target fitting. These are not cipher/language exclusions.

## Fixed model and evidence boundary

The Analytical Overview's classical progressive-alphabet discussion motivated
one exact recipe, not an authenticated Noita construction:

```text
code_i = (ciphertext_i - i) mod83
plaintext_i = F(code_i)
```

The numeric clock resets to0 and advances+1 each panel, including first symbols.
Only one shared homophonic character map F is fitted. No phases, clock steps,
headers, skips, deck keys, cribs or plaintext alignments are selected. N01's
conditional window rejection and N20's invalid prediction audit remain unchanged.
No modification of N17's evaluated recipe is involved.

All 1,036 canonical symbols come from `data/corpus.json`, unchanged. Coordinates
are zero-based, header-inclusive, half-open. Training is the first floor(2*n/3)
cells per panel: 688 total. The remaining 348 cells are scored after freezing
the highest-training-score map from 8x250,000 proposals, exactly the N06 fitter.
Four unchanged English/Finnish space/letter resources and scores are tested.
All target data were previously exposed; these are retrospective checks.

## Calibration and the preserved unavailable carrier

Both final20%-resource passages, offsets24,000 and25,200, were length-preflighted
for all modes before fitting. They are disjoint per mode; modes can share
underlying source words and are not independent source replications. Nothing
was truncated, repeated, replaced or shifted after evaluation.

| Mode | Plant | Training accuracy | Frozen suffix accuracy | Result |
|---|---:|---:|---:|---|
| English + space | 0 | — | — | UNKNOWN_CARRIER, 100 draws exhausted |
| English + space | 1 | 100.00% | 100.00% | pass |
| English letters | 0 | 100.00% | 100.00% | pass |
| English letters | 1 | 99.85% | 99.14% | pass |
| Finnish + space | 0 | 100.00% | 99.71% | pass |
| Finnish + space | 1 | 100.00% | 100.00% | pass |
| Finnish letters | 0 | 99.56% | 95.69% | pass |
| Finnish letters | 1 | 98.84% | 99.14% | pass |

The first pre-fit test initially asserted that every generated plant must be
ready, although the protocol explicitly allowed UNKNOWN_CARRIER. It stopped
on the first unavailable carrier, after the two independent generators had
already agreed. This assertion was corrected to retain and report UNKNOWN,
**without changing any source, offset, key, pool, seed, draw limit or fitter**.
The failure remains in the original result. No English-space target/control
fit was authorized; that mode is incomplete capability, not a failed Noita fit.

A separate **post-evaluation, zero-fit** diagnostic explains the obstruction.
In this frozen synthetic E4 passage, positions[71:73] are `gu`, with singleton
codes76 and75. Their ciphertexts are respectively (76+71)mod83=64 and
(75+72)mod83=64. A ciphertext double is therefore unavoidable for this fixed
synthetic pool assignment. Explicit-wheel reachability also finds the empty
carrier path at position72. This excludes only that plant/pool combination,
not English-space decoding or the underlying cipher. No plant was repaired.

## Frozen target outputs

| Admitted mode | Target suffix score | Per character | Controls with worse suffix score |
|---|---:|---:|---:|
| English letters | -1374.048688 | -3.948416 | 15/16 |
| Finnish + space | -1491.791026 | -4.286756 | 15/16 |
| Finnish letters | -1264.136476 | -3.632576 | 12/16 |

All three beat constant baselines, but none meets the frozen all16control
criterion. All **27 complete panel outputs** were inspected; none gives a
coherent connected message. English-letters E1 is:

```text
oodneofgeastonehotetoothereatateiniabehundthedononglooseddebthadntaodasterstridwntrletmmaatsiwiriwv
```

Short Finnish-looking phrases in common openings do not rescue the incoherent
full texts. All original full outputs, keys, training selections and suffix
scores are preserved in `results/progressive_clock.json`. No other step,
phase, key, language or alphabet layer was tried after inspection.

## Controls, verification and cost

Sixteen global raw-label permutations preserve every raw literal copy,
equality/isomorph pattern, length, histogram shape, full alphabet and no doubles.
After the codec they change1,000–1,036cells. Each of all83code labels has
inconsistent images under every control: none can be absorbed into one global
code renaming of F. Controls are numeric-structure sensitivity checks, not
discovery p-values. Every admitted target/control receives the same fitting
and restart-selection budget. Multiple language modes are not free evidence.

Pre-fit checks pass100random full-corpus-sized forward/inverse/wrap/prefix
checks, all16control invariants, full source availability and independent plant
replay/status checks. The unchanged N06 cache/scorer test suite also passes.
The independent audit imports no optimizer. It rotates an explicit83symbol
wheel instead of subtracting position, regenerates raw controls and all frozen
carrier draws, reconstructs scalar language scores and verifies keys, hashes,
restart seeds/budgets, training selection records, constants, gate decisions,
frozen texts and control ranks.

All **58 completed fits / 464 restart records / 116 million recorded proposals**
are verified. Seven planted fits and three target+16control groups were run;
the unavailable carrier received no fit. No optimizer timeouts occurred. This
is not an exhaustive optimality proof or validation of a historical Noita key.
F has nominal83log2(L)bits:390.14 for English letters,407.27 for Finnish-space,
403.21 for Finnish letters, before source/model/selection and carrier costs.

## Reproduce and hashes

```text
uv run --no-project --with numba python -B experiments/homophonic_language/test_scores.py
uv run --no-project --with numba python -B experiments/progressive_clock/test_engine.py
uv run --no-project --with numba python -B experiments/progressive_clock/run.py
uv run --no-project --with numpy python -B experiments/progressive_clock/check.py
uv run --no-project --with numpy python -B experiments/progressive_clock/diagnose_carrier.py
uv run --no-project python -B verify.py
```

- Original results SHA-256:
  `ec415f608c659cd1bac1f4151ad549abeff3bdcd17c1b218b004bf6f8e8a1019`.
- Independent audit SHA-256:
  `6354f2a73f596fe18c9a11f702f334b1432989f3f296a2a3eceba7d08b272677`.
- Separate no-refit carrier diagnostic SHA-256:
  `2d033890688449dfcc791e77af2adb747674a1076e19e793c365cf00347bcd19`.

The original report remains unchanged, including its pending-audit status
string; the separate audit records completion. Exact input/source/model/code/
protocol/key hashes are retained. The full mechanism/key, meaningful complete
plaintext and independently distinguishing solution evidence remain unrecovered.
Experiment integrity and baseline verification do not solve the puzzle.
