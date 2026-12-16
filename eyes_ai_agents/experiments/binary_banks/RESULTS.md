# N89: exact parity obstruction to the three-word fixed-insertion recipe

**All 83 initial-center choices are obstructed under the specified equal-selector
word assumptions.** Nine force a forbidden identity selection. For each other
center, summing just 2–4 necessary bank equations yields even integer
coefficients with an odd right-hand side. No integer bank assignment can satisfy
such an equation. These are exact arithmetic certificates, independently checked,
not a native solver flag or timeout. This is not a solution to Noita.

Exact exclusion scope: no SHARED RESET 83-card initial deck with fixed insertion
position, emitting the selected card then removing/reinserting it, treating all
first symbols as ordinary and forbidding selection of the insertion position,
can satisfy ALL THREE identical-selector-word assumptions:

- E2[39:71] = E2[74:106]
- E4[57:90] = E5[58:91]
- E4[68:102] = W4[71:105]

These are hypotheses about selector words, NOT ciphertext/plaintext facts. The
contradiction uses only the 946-cell training prefix and holds before applying
the cap-26 restriction or choosing initial within-bank orders. It does NOT
exclude other deck mechanisms, other word alignments, identity-allowed/header-
omitted recipes, plaintext languages, or Noita's puzzle generally. N82's original
native flag remains unverified in its own record; this is new separate proof.

## Why parity is decisive

Equal physical selector slots must lie on the same side of insertion. Merge
their reserve tokens into same-bank components. If two equal-slot events are
repeats, their same-bank reuse distances must agree. With x=1 for a left-bank
component and 0 for a right-bank component, distinct intervening token sets A/B
give the necessary equation

    sum(A colors) - sum(B colors) + (|A|-|B|) x[selected component] = |A|-|B|.

The signs follow separately from the left and right distance formulas. N88
independently checks this compilation against inverse token ownership and
physical keys. N89 exhaustively enumerates the resulting binary systems and
finds ZERO bank partitions. Post-fit GF(2) certificate extraction provides a
shorter proof, without modifying the model, equations or evaluation.

For example, center H=0: summing the relations for equal-slot pairs
E2[43]/E2[78] and E2[59]/E2[94], after ALL three windows' same-bank merges, gives

    -60 x0 - 2 x1 - 4 x2 = -33.

The left side is even for every integer assignment; the right side is odd.
The component membership and exact source equations are retained in N88's
report. Each of the other 73 nonstructural centers has its own independently
verified certificate. No initial order, active set or letter choice can repair
this contradiction while all listed assumptions are retained.

## Calibration, artifacts, and limitations

64 degree-4 fixtures agree with brute-force binary color enumeration; all214
compatible physical keys survive the necessary bank/support conditions. Three
exposed N81 known-positive plants retain their true bank partitions: 2/64/2
binary solutions at their given centers. Their true repeated-slot support lower
bounds are20/20/21, within cap26. The unaligned N80 case has82free variables and
is UNKNOWN_DIMENSION under the fixed16free-variable limit; never excluded or
resampled. This is conditional necessity/calibration, not unique-key recovery.

The actual systems have1–3free rational variables, so enumeration is complete
within the fixed65,536free-assignment/system limit. None produces binary bank
solutions; repeated-rank cap tests therefore have no actual partitions to score.
No order fitting, suffix evaluation, letters, native solver or statistical rank.

The sole enumeration run wrote its complete frozen report in0.174seconds, then
exited1 at a cosmetic min/max print on the empty partition list. The original
code, report, failure and lack of rerun are preserved in FAILURES.md. Do not
describe that process as a normal successful exit. Independent checker exited0
and verifies the saved results and every arithmetic certificate.

Independent checker imports no producer. It uses the separately implemented
inverse-ownership relation compiler, forward echelon/back-substitution, tiny
direct color enumeration, physical inverse positions, and direct integer parity
sums. This is a same-agent independent implementation, not external replication.
Exact source/key/input hashes carry through N88 and its audit. All1036actual
cells are retained;946prefix used/90suffix unused, zero-based/header-inclusive/
half-open. Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Report:9c2a6433bc995a4935a575b177123443b0548f08032b7b15ff00150e4ae8d458.
Parity certificates:3cf53aeaf402df2ee246d52cb51c4e9e3b18fd0a219669488aba7d3d20ac65bc.
Checker:22e45a5494417be7352f1128b269468051409dafb84d4e06cb0cfdc7e63b76cf.

Next inference must explicitly change or omit an unproved assumption and be
registered as a different test. Do not change this recipe after evaluation to
rewrite its obstruction as success. The broader goal remains an independently
identified mechanism/key and meaningful, validated plaintext.
