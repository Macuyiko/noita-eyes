# N355: multiplicative reset reading produces no coherent plaintext

The frozen English and Finnish decodes are incoherent across all nine panels.
The matched control also produces word-like fragments. Reading all36complete
actual/control panel strings (4108body display positions including paragraph
markers) yielded no plaintext lead. Manual coherence review is not a formal
exclusion of the mathematical family or either language.

This tested one precise model: raw0 is an external nonzero IV; nonzero body
values give multiplier c/previous mod83 in2..82; a body zero is a paragraph
separator and resets previous=1. One homophonic multiplier-to-character map
is learned. No arbitrary state ordering, logarithm, offset, alternate marker,
reset, alphabet lookup or header policy was searched. Unlike N17, this uses
ratios rather than discrete logarithms of differences. Zero's role remains
unestablished. The value27 has no special role in this experiment.

All four fresh supplied-key calibration fits passed the frozen90%gate:

| Language | Fixture | Correct reserved nonseparator characters |
|---|---:|---:|
| English37 | 0 | 345/345 |
| English37 | 1 | 343/346 |
| Finnish40 | 0 | 339/347 |
| Finnish40 | 1 | 346/347 |

These are fresh carrier/maps on already available cached prose, not new authors
or proof of general solver capability. Fixtures use all nine full panel lengths,
and one chosen existing source-space becomes a paragraph break in each of the
same six zero-containing panels. This punctuation choice is explicit, not
arbitrary deletion of nonspace source letters. No replacement fixture or fit
retry was used.

Both admitted actual/control fits used eight starts x250000proposals each.
Across four calibrations and four actual/control fits,64starts/16million nominal
proposals completed. No600second between-start safety triggered. The highest
training-objective map was frozen to disk before evaluating its reserved cells.
All actual data were already exposed, so this is retrospective evaluation,
not a blind historical prediction. No suffix-based key or parameter selection.

| Language | Actual reserved score/character | Control reserved score/character |
|---|---:|---:|
| English | -4.890215 | -4.953682 |
| Finnish | -4.368325 | -4.304920 |

These are smoothed4gram-plus-monogram heuristic scores, not message probabilities.
The small English edge and Finnish deficit against ONE control do not establish
meaning or statistical significance. Isolated words/phrases in the fitted outputs
were not promoted to cribs. The full decoded text is retained in result.json.

The global control permutes labels2..82 while fixing0and1. It exactly preserves
every raw equality, literal copy, isomorph, marker/reset1 position, framing,
frequency multiplicity, panel length and no-double property. It disrupts the
literal numeric ratio relation being proposed; equivalent global bijections
would not be negative controls for a model with an arbitrary hidden ordering.

Full1036-cell corpus retained. Nine explicit IVs and six explicit paragraph
markers leave1021character cells:675fitted and346reserved. The reserved interval
also contains two paragraph markers, so claiming348character predictions would
be wrong. Markers are retained as newlines and language4grams do not cross them.
Cipher arithmetic is computed on the full continuous stream before the split.
Raw coordinates are zero-based, header-inclusive, half-open; fit
raw[1:floor(2*n/3)), reserve raw[floor(2*n/3):n).

Before fitting, all6642state/multiplier roundtrips, explicit reset/forbidden-ratio
fixtures and all supplied-source full decodings passed. The independent checker
uses forward multiplier enumeration rather than modular inversion. It separately
normalizes both language resources, reconstructs EVERY dense4gram probability
from Counter counts and checks exact model hashes. It checks every retained
restart map's scalar score, training selection within1e-6floating tolerance,
frozen hashes, full outputs/markers,675/346counts, all4144fixture raw cells,
source paragraph-space positions, accuracies and control construction. PASS.
It does not audit every proposed annealing move or claim a global optimum.

The initial checker used sorted JSON object order to advance through fixture
source prose, which contradicted the explicit canonical panel sequence. The
checker-only correction and preserved original are documented in AUDIT_NOTE.md.
No producer, source, model, key, budget, gate or result changed; no fits reran.

Result SHA256:
16cc1750c9bb6c7cee5522a3984713ed47725a319e6653f3194380b90d4de24b.
Checker SHA256:
2cbcc31ee08fe68267b5304e7d274f1336f8c3399f1195b2f3afeb3a4a090277.
Exact corpus/model/resource/helper/code/plan/fresh-key/frozen-key hashes are
retained in result.json, check.json and each .frozen.json file.

No historical mechanism, key, language or plaintext has been recovered. This
specific reading is parked; these results do not justify extra reset/marker/
ordering/alphabet variants or an expanded keyword/source hunt.

Commands:

    uv run --no-project --with numpy==2.3.5 --with numba==0.62.1 python -X utf8 -B experiments/multiplicative_reset/run.py
    uv run --no-project --with numpy==2.3.5 python -X utf8 -B experiments/multiplicative_reset/check.py
    uv run --no-project python -X utf8 -B verify.py
