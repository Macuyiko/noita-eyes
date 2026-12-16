# N365 — repetition hypotheses do not alone establish hidden memory

The three primary repetitions, interpreted with their first cells as entry
states, are jointly compatible with a deterministic reversible feedback cipher
whose entire state is the previous ciphertext symbol. A constructed19-input
lookup-table example exactly replays all1036 raw cells (9 transmitted IVs,
1027 outputs), honors all96 declared input equalities, and forbids adjacent
raw duplicates for every possible input. Its input codes are invented, not
letters or plaintext. This is a compatibility countermodel, not a solution,
a short/simple key, or evidence of a19-character alphabet.

| Assumed equal-input windows | Minimum passing tested memory, output framing | Entry framing |
|---|---:|---:|
| H1 E2[39:71]~E2[74:106] |1|1|
| H2 E4[57:90]~E5[58:91] |1|1|
| H3 E4[68:102]~W4[71:105] |2|1|
| Joint H1,H2,H3 |2|1|

Memory m means the stationary table sees the preceding m raw symbols, with
the first m cells free for initialization. Output framing assumes the inputs
at every paired cell are equal. Entry framing excludes the first paired cell
from input identity, following the ordinary-deck entry distinction. Neither
framing is established plaintext. No input alphabet cap is used for rejection.
Passing means observed partial tables are realizable; it does not identify a
historical mechanism or the true memory size.

The only extra m1 rejection has a one-edge certificate:

* E4[67:69]=[26,79].
* W4[70:72]=[26,63].
* If the inputs at E4[68] and W4[71] are the same, a deterministic encoder
  seeing previous ciphertext26 must emit both79 and63. That is impossible.
* Treating E4[68]/W4[71] as entry observations removes exactly that input
  equality. The entry-framed conjunction then passes m1.

These cells/windows were already exposed; this is a new scope test, not a new
independent ciphertext discovery. All8 memory hierarchies reject m0; all pass
m2..32. At m1 the passing partial tables use at most19 arbitrary codes; m2
uses at most4. These are greedy coloring upper bounds, not minimum alphabets
or language identifications. The many free lookup entries explain why such
fits should not impress us as cryptanalysis.

After the frozen test and its audit finished, a disclosed deterministic
completion filled727 missing entries of the entry-framed joint m1 table with
the smallest unused legal output per row. This leaves850 observed entries
unchanged. The resulting83x19 table has1577 entries; its naive fixed-width
description is10053 bits, before meaning/selection costs, versus about6605 bits
for the1036 raw values. This is a nominal representation comparison, not an
optimal code length or a claim that the completed table is random. The
completion is an existence witness only and supplied no prediction. Its
construction rationale and post-result timing are in COMPLETION_NOTE.md.

Crucial boundary: reversible here means unique input decoding given visible
context and ciphertext. Per-input state transitions need not be permutations.
This is NOT an ordinary GAK/XGAK deck/group-action realization and does not
refute hidden-state deductions made with additional, valid group/readout
assumptions. Nor do output coincidences alone establish that those assumptions
hold. Random homophone choice, a private clock/register, or persistent deck
state are outside the finite-ciphertext-memory rejection scope.

A separate explicit two-bit-output/four-input machine with one hidden bit
roundtrips while coalescing at ciphertext0 and diverging under the same next
input2: inputs[1,0,2]/[2,1,2] emit[1,0,2]/[2,0,3]. Thus even the direct m1
rejection cannot exclude small finite-state machines generally. This is a toy
boundary example, not an Eyes candidate.

Validation:168 exhaustive tiny binary table-oracle cases before target use;
eight fresh full-nine known-machine fixtures (m1/2/4/8,37 inputs),8288 raw
fixture cells independently replayed;264 actual decisions;4224 decisions
under16 global raw renamings, all invariant as mathematically required. Those
renamings are invariance checks, not null samples or independent confirmations.
The independent checker imports no producer, rebuilds forced components with
graph traversal, verifies all rejection paths and partial-table colorings,
and checks every known-key/source seed. A separate completion checker verifies
all1577 entries, full replay, unique decoding and96 hypothesized identities.
No plaintext/language search, recovery accuracy claim or unseen evaluation.

Producer session3240 exited0 in35.294s; both independent checkers PASS.
Exact corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Result SHA256:
`903c03df5ed999297692877a0236cfd1f686870babaaff3cf692658c3acaaa79`.
Countermodel SHA256:
`3679d449d78fd995d93820eaacf4939408c41e8c86bc8c948c3802a74a0f3568`.
Input/key/code/plan hashes are in the result and checker receipts. Coordinates
are raw zero-based, header-inclusive, half-open; certificate flat indices
explicitly concatenate panels in corpus order. All1036 raw cells are retained.

Consequence for next work: the repetitions do not choose between generic
visible feedback and hidden-state machines by themselves. A useful next
mechanism must earn its place through a constrained rule, language recovery
and prediction; this result is no reason to fit another arbitrary lookup table
or to assume a Turing tape merely because it can reproduce these patterns.
