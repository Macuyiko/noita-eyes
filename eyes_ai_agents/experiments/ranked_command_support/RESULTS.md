# Ranked83-command variant requires at least80 positional input commands

**Exact conditional support bound, not plaintext recovery.** Across every tested
rank chart and every admissible initial head, the826actual training cells
require at least80distinct positional commands. This is not a bound on plaintext
characters unless each character has one fixed command. Multiple commands per
character, state-dependent input coding or tokenization remain separate models.

Unlike N789, this test allows all83nonblank position triples. It does not assume
universal no-adjacent-repeat or rule out the three reverse/return moves. N789's
80-command exclusion is unchanged, not rewritten into success. With83commands
any ciphertext can be replayed under any complete chart/head; replay itself
therefore carries no cipher-identification evidence.

## Family and split

Same lex/colex9choose3-minus-blank initial charts, affine(a*c+b)mod83tile ranks,
all84blank ranks,82nonzero multipliers and83offsets:1,143,408charts. Initial head
first3cards form the blank; their internal order and the other6orders are unknown.
The support bound even allows those orders independently per panel. Shared rank
chart/blank and ordinary raw first symbols remain premises. Arbitrary charts,
different numeric readouts or header/IV interpretations are not covered.

Full sole data/corpus.json1036cells loaded. Explicit training prefixes are the
same as N789:826cells;210reserved from inference. All target data previously
exposed, so the split is retrospective. No input alphabet cap, language, crib,
word tie or statistical significance test.

## Bound and predictive calibration

| Case | Minimum forced command count | Charts attaining it | Frozen decoder's full training support |
|---|---:|---:|---:|
| sparse source790000 |37|2|49|
| sparse source790001 |37|2|47|
| Actual Eyes |80|4|81|
| N770control770000 |81|464|82|
| N770control770001 |80|4|80|

The minimum is exact for the **forced-command lower bound**, not necessarily
the exact minimum full decoded support over every initial head. Ambiguous early
commands are omitted from the lower bound. Choosing the canonical head can
introduce extra early command IDs, explaining49/47versus37in the sources.
The actual claim is the rigorously established lower bound80, not exact
minimum80on the full plaintext command stream.

Two fixed generated sources use37-command subsets of all83, without output
rejection. They cover83CTlabels and have11/5adjacent CTdoubles, respectively;
these are mechanical sparse-support fixtures, not no-double matched nulls.
Their true training inputs use exactly37commands. The complete census finds
minimum37and the corresponding generating rank-chart classes. Freeze the
first minimum chart and canonical head, then supply the held-back true commands:
both decoders predict210/210reserved CTsymbols,420total. No source input/key
is used by the census or key selection. Source heads are not claimed recovered;
the prediction validates their post-prefix states on reserved input sequences.
The two chart copies per source have the lex/colex card-reflection gauge noted
in N789; they are not independent solutions.

For actual/control diagnostic decoders, reserved CT is merely decoded. Actual
has two new command IDs outside the selected training support; this is neither
a successful forecast nor a family exclusion, because unseen characters/tokens
were not forbidden. The frozen diagnostic is not a recovered historical key.
The actual bound is similar to both matched controls; no separating signal or
meaningful text is established.

## Exact finite certificates

Stable extraction orders cards by their membership history. When every current
history block is entirely selected or entirely unselected, the positional input
triple is uniquely determined regardless of unknown initial within-block order.
Every such command belongs to every complete physical decode. Count their
union across panels, never guessing an ambiguous command.

The census may prune a chart once its running count exceeds its chunk's best
completed count. It records the stop position and witnessed count for every
chart. All recorded counts are lower bounds; minimum-count charts complete
all826symbols. Thus every chart has at least the final global minimum, and
the completed minimum charts witness the attained forced-count value.

All5,717,040chart cases complete over5datasets,16fixed chunks per case,
120s/chunk watchdog; no timeout/native cipher solver or untested key interval.
Each native case takes about1.1..1.3s wall on this machine.

The separately written audit.c uses per-card normalized history ranks and
availability histograms, not the producer's ordered bitmask blocks. It checks
all5,717,040receipts and complete-minimum witnesses. Its colex chart is built
with combinatorial-number ranks, independently of the producer's nesting order.
check.py checks exact input bytes/index coverage/hashes, all native audit logs,
1000tiny explicit-head oracles, all source full physical forward/decode/reverse
histories, frozen chart selection and all420reserved source predictions.
Audit PASS. Source keys, exact rank parameters, complete decoded diagnostics,
native artifacts/compiler/checker hashes are retained.

## Consequence

Removing N789's80-command restriction does not expose a small fixed-command
input alphabet in this rank-chart family. Any one-command-per-input-symbol
interpretation needs at least80symbols already in the826training cells. This
does not assert that Noita's real alphabet is large or exclude a homophonic
input layer,83-token stream, arbitrary chart or other cipher mechanism. No
language or plaintext has been identified, and adding an unspecified coding
layer would not constitute a recovered solution.

Coordinates zero-based/header-inclusive/half-open. Current small N789rank
helpers are pinned, no old workspace dependency. Native compiler metadata and
canonical source/diagnostic key hashes are in build.json/manifest.json. Inference
command: `uv.exe run --no-project python -B experiments/ranked_command_support/run.py`;
independent checking: corresponding `check.py`.
