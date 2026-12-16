# Ranked moving-triple charts: recovered controls, actual finite family excluded

**No actual key or plaintext.** The exact N71880-command mechanism cannot fit
the actual training prefixes using any tested affine lex/colex rank chart,
with any allowed initial head. The arbitrary-chart moving-triple family remains
open. This does not exclude an83-command variant lacking N718's three extra
return-command prohibitions, different rank encodings, per-panel charts, or
first-symbol metadata semantics.

## Construction tested

Use9ordered cards and84unordered triples as moving-blank board positions.
The chart ranks triples in lex or colex order, omits initial blank rank k,
and places ciphertext tile c at nonblank rank(a*c+b)mod83. Enumerate all
2orders*84blanks*82nonzero multipliers*83offsets=1,143,408charts.
No arbitrary lookup permutation, word tie, crib, language or26/37alphabet cap.
The80allowed commands exclude position triples012/013/034/345, as in N718.
All raw first symbols are ordinary emissions under this particular model.

The source corpus is the sole full1036data/corpus.json. Explicit retrospective
training uses raw prefixes at cuts79,82,94,81,109,99,95,96,91 in panel order,
total826cells. The other210cells per dataset are reserved from inference.
All actual data were previously exposed historically; this is not blind target
prediction. No target suffix was evaluated because no prefix key exists.

## Recovery and frozen suffix prediction

Two fixed sources use the same physical mechanism with known rank keys and
iid80-command inputs, full panel lengths, no rejection sampling or word ties.
Keys and input words are withheld from fitting. Fit first4/5CT prefixes, choose
the first complete key in registered chart/head order, freeze it, then give it
the held-back true input commands and predict the reserved ciphertext.

| Case | Charts rejected | Screen survivors | Frozen complete key | Reserved check |
|---|---:|---:|---|---|
| source789000 |1143406|2|Yes|210/210CTsymbols predicted|
| source789001 |1143406|2|Yes|210/210CTsymbols predicted|
| Actual Eyes |1143408|0|None|Not evaluated|
| N770control770000 |1143408|0|None|Not evaluated|
| N770control770001 |1143408|0|None|Not evaluated|

Both recovery/prediction gates pass, so target/control inference proceeded.
The two survivors in each source are equivalent: colex rank k is lex rank83-k
under card reflection c->8-c, with nonblank rank reversed. The corresponding
parameter map is(a,b,k)->(-a,82-b,83-k)mod83 for affine entries. The independent
checker verifies all84rank identities and6972omitted-rank identities. They are
not two independent recovered keys or supports.

The selected initial heads need not equal the generating heads. Membership
histories eventually determine their order; recovered keys are future-equivalent
after the fitted prefixes, as verified by exact source-suffix prediction.
First legal heads required745and1frame trials respectively. The auditor checks
every earlier frame failed using training data only. No future output or true
input is used to select a chart/head.

## Complete finite rejection certificates

Stable extraction gives an ordered partition of cards with equal membership
histories. Initially the blank3cards precede the other6, with all orders within
each block allowed. For a selected triple, count its possible position triples
over those within-block orders. If all possibilities lie in012/013/034/345,
that chart is impossible. Earlier legality correlations are deliberately ignored,
making this a sound relaxation. Each rejected chart stores a concrete panel/
prefix position. Even independent initial within-blank head orders per panel
cannot rescue these certificates; the shared initial chart/blank still matter.

The native census exhausts all1,143,408charts per case, in16fixed index chunks,
with120s watchdog per chunk. All chunks complete; each case census takes
0.24..0.38s wall on this machine. No solver or UNKNOWN status. Actual has zero
screen survivors, so no untested head completion can rescue this finite family.

check.py independently verifies **all5,717,036negative chart receipts** using
arbitrary-precision per-card membership-history integers and explicit possible
position sets, rather than the producer's block refinement/count method. It
also checks all input bytes/key-index coverage, all source known keys, complete
forward/decode/reverse physical histories, frame selection and all420reserved
source predictions. Tiny5-card histories provide1000explicit-head possibility
checks before inference. Audit PASS. Native C/compiler/executable and all exact
input/key/result/checker hashes are retained.

The matched N770controls preserve relevant histograms/bigrams/copied paths/H3
structure; their rejection is not a significance result or identification of
an alternative mechanism. The numerical rank hypothesis itself was motivated
by simplicity, not authenticated construction evidence. No chart/rank variants
are added after evaluation. The tested chart family is closed here; do not
extend an arbitrary-chart solver timeout based on this narrower finite result.

All coordinates zero-based/header-inclusive/half-open; actual source remains
full1036cells with training split named explicitly. Current N718codec is small
and pinned, old workspace unused. Reproduce inference with `uv.exe run
--no-project python -B experiments/ranked_moving_triples/run.py` (native binary
already built); independent audit is the corresponding `check.py`.
