# Literal coordinate fractionation does not reduce the alphabet

All3288 tested direct coordinate-fractionation profiles need at least83
decoded symbols on the actual corpus. None is compatible with an injectively
represented plaintext alphabet of37 or fewer symbols. The minimum is the
identity-length block, not a decoding. This is a narrow exact support
exclusion; no cipher, plaintext, key or language is identified.

## Construction and finite scope

Write each canonical value as a three-digit base5 vector. For a block of
p vectors, either read its coordinates column by column and regroup into
triples, or apply the inverse matrix rearrangement. Test each of6 incoming
axis orders, both directions, both ordinary-position0/external-position0
conventions, and every p1..137. Any larger p is equivalent to a whole-panel
block because137 is the maximum panel length. Partial blocks keep all cells.

This is a quinary coordinate-fractionation hypothesis, analogous to the
layer/row/column idea in a
[Trifid implementation's description](https://github.com/stblake/colossus#trifid).
It is not standard27-cell Trifid, not an authenticated Noita construction,
and no foreign implementation was executed. Its motivation is simply the
visible three-coordinate representation. The exact local executable rule,
not the analogy, defines this experiment.

A secret assignment of37 characters to37 plaintext cells does not change
how many distinct inverse cells occur, so character names are unnecessary
for this screen. A uniform global renaming of the5 eye-direction digits
also cannot change support: a bijection applied independently to every
digit commutes with reordering those digits, inducing a bijection on every
resulting triple. Arbitrary ciphertext-to-cube permutations, distinct
per-axis digit keys, homophones, feedback, different per-panel periods,
arbitrary block offsets or changed grouping are outside the scope.

The test does not exclude plaintext alphabets of83 or more symbols, words
as symbols, general fractionation, unknown-code-chart Trifid, or transposition
in general. N326's whole-token native-column reading and N447's separable
state shuffles are different prior tests.

## Frozen selection and controls

All parameters were enumerated, not optimized heuristically. The same3288
profiles were scored for the actual corpus,4 frozen N759 controls, and a
fresh planted source. The full-corpus statistic is the number of distinct
decoded triples. Separately, select the smallest first-six-panel support,
breaking ties by frozen enumeration order; freeze that alphabet and count
outside-alphabet cells in the remaining3 panels.

|Dataset|Minimum full support|Training-selected profile|Training support|Last3 outside-alphabet cells|
|---|---:|---|---:|---:|
|Planted37-cell source|37|unmix,identity axes,p13,ordinary0|37|0|
|Actual|83|identity,p1,ordinary0|82|3|
|Each of4 controls|83|identity,p1,ordinary0|82|3|

The actual result does not distinguish it from these controls. This is
not a statistical signal or4 independent replications. The remaining3
actual panels were historically exposed; panel selection here is retrospective,
not blind plaintext prediction. Actual plaintext was never supplied.

The positive source uses37 arbitrary cube cells, seed764000, period13 and
the full9-panel lengths. Its ciphertext may use values0..124, and is clearly
stored separately from the actual0..82 corpus. Selection on its first6
panels recovers the original period13 and its37-cell support; all last3
decoded panels stay in that frozen alphabet. This checks detection of the
specified construction, not identification of a historical key or language.

## Verification

Producer finished in under4 seconds, below its120-second cap. The separate
checker imports no producer. It builds and inverts1644 flat-coordinate
index permutations, reruns all19728 dataset/profile scans, verifies every
support/selection/continuation score, and independently forward/inverse
replays all1036 planted cells. It also verifies actual corpus identity,
frozen-control content, histogram/bigram preservation and exact input/code/
plan/key hashes. Audit PASS. Full score arrays and hashes are retained.

The sole actual analysis corpus is data/corpus.json, all1036 cells loaded
unchanged. The external-position0 profiles model1027 cells and explicitly
name the9 external cells; no silent truncation. Positions zero-based,
header-inclusive; intervals half-open. No plaintext ties or language model.
