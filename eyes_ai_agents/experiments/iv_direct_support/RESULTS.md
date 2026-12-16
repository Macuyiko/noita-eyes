# N208: direct support minimization fails conditional recovery

**All four original/global generated-puzzle views fail the frozen recovery
gate.** This method does not justify an actual Eyes fit or any model exclusion.
The initial top was supplied; no unknown-head recovery or plaintext inference
was attempted. The Eyes puzzle remains unsolved.

The model is N188's common 83-card reset, first-card IV swap without rotation,
then non-top emission/swap followed by an arbitrary 82-reserve permutation.
In conditional token coordinates a candidate G requires exactly
A_G = union of G^t(x[t]) over the observed prefix. Compatibility at the tested
cap needs |A_G|<=30. This experiment fits that exact requirement directly,
using capped-count integer smoothing before the final exact-support stage.
It does not use N198/N199's empirical transition-moment objective.

Fresh keys 208001/208002 generate full nine-panel corpora at the original
lengths, without coverage conditioning. Related global views 208101/208102
have identical indexed inputs by design, so they test invariance rather than
independent recovery. Controls shuffle conditional token prefixes and suffixes
separately and invert ownership; their split counts/IVs are preserved, not all
raw contexts or all-head statistics. No Noita p-value is inferred.

| View | Selected support | Frozen suffix admission / 348 | Accepted moves | Neighbor batches |
|---|---:|---:|---:|---:|
| source0 | 74 | 327 | 41 | 46 |
| global0 | 74 | 327 | 41 | 46 |
| control0 | 78 | 337 | 23 | 28 |
| source1 | 76 | 322 | 31 | 36 |
| global1 | 76 | 322 | 31 | 36 |
| control1 | 77 | 331 | 34 | 39 |

The known generator keys require only 30 positions. Their scores are strictly
better than the selected keys at **every** frozen smoothing stage, in all four
source/global views. This post-fit diagnostic was specified before source
generation; it supplies no fitting initialization or accepted move. It shows
that the known good witnesses beat these selected local optima, not that the
objective is globally identifying or that no alternative witnesses exist.

All six jobs reach a local minimum at every stage K=16,8,4,2,1. No stage hits
the 32-move cap; no job reaches the 120-second safety condition. Fitting takes
34.857662 seconds total, 4.342..6.969 seconds per view. No retry, extra seed,
budget extension, objective revision, or suffix-guided selection is used.
The gate required support<=30 **and all 348 suffix cells admitted** under the
frozen selected G/A in every source/global case. It fails on support and suffix.
The wide-support suffix admission figures are mechanical membership counts,
not character accuracy or recovered meaning.

Validation:

- Producer repeated-power batches and independent cycle-coordinate batches
  agree on all 231 recorded neighbor batches / 767,151 candidate scores,
  including best-pair ties, strict moves, local stops, state counts, selection,
  and key hashes. The checker imports no fitter or old framework.
- Before full fitting, 64 tiny neighbor fixtures cover all five stages;
  153 small full-permutation cases check exact support counting. The independent
  checker regenerates every fixture and its receipt.
- Fresh physical sources reproduce all 2,054 original body cells with a
  separate card-position emitter. Conditional ownership uses a fixed-slot
  swap table instead of producer ownership dictionaries. Source/global/control
  RNG, full streams, split counts, and input masks are independently checked.
- Selected keys mechanically replay all 4,074 source/control prefix body cells
  with their recorded large supports. This establishes compatibility with those
  large supports only; it is not recovery under the 30-position cap.
- Four damaged receipts are rejected: batch-score hash, selected neighbor,
  support indices, and suffix count.

The sole actual corpus data/corpus.json is loaded for original lengths/hash
only; no actual token fitting, objective, key or control rank is computed.
Its SHA256 is
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All 1,036 cells remain intact. Synthetic fitting uses 679 body prefix cells
plus nine IV headers; 348 suffix cells remain outside the fitter and selected
key decision. Body t=fullpos-1; coordinates are zero-based, header-inclusive,
half-open. Actual data were previously exposed. NumPy 2.5.4 and its native
core hash, protocol/producer/input/key/event/state/job/checker hashes are bound
in the JSON artifacts. There are no native SAT calls or solver timeouts.

Commands, both terminal exit 0:

```text
uv run --no-project --with numpy==2.5.4 python -X utf8 -B experiments/iv_direct_support/run.py
uv run --no-project --with numpy==2.5.4 python -X utf8 -B experiments/iv_direct_support/check.py
```

Audit status: PASS_DIRECT_SUPPORT_CONDITIONAL_AUDIT. Prior failed gates and
N207's distinct affine-base exclusion remain unchanged. A further method needs
substantively stronger coordinated moves or independent construction evidence;
more unchanged local steps cannot leave these strict local minima.
