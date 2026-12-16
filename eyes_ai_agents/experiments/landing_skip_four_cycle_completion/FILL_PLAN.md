# Fill all missing cycles in the 37 partial inputs

Use the first archived 37-color partial book for each case
and its fixed-point matching. With the added fixed points,
each input has an even number of missing labels. For an
input with residue two modulo four, add one transposition
and cover the remainder by four-cycles. For residue zero
add only four-cycles. Every prospective cycle must preserve
unique directed-edge ownership and the disjointness of
first and opposite two-step landings. Transpositions may
not touch any fixed label. Keep every observed cycle.

Order inputs by number of missing labels, with seeded
tie-breaking. For each input do bounded recursive exact
cover restricted to at most 128 options per node and
20,000 nodes per input. Prefer to reuse currently known
opposite pairs. Keep the first completion for each input.
Use at most eight attempts and 40 total seconds per case.
First run the two controls at the common 37-input target
size. Their generating books had different sizes. Require
at least one fully verified 37-input control before trying
the Eyes fills. Failure only concerns this heuristic.

Verify every completed input is a permutation of all 83
labels and its fourth power is identity. Check all states
for unique decoding and every inverse, replay the full
1,009 emissions and all 93 ties, and check that the exact
frozen observed modes were preserved. Save the full
codebooks, decoded code streams and exact hashes. A full
Eyes book would prove compatibility for that mode pattern.
It would still require evidence identifying historical
plaintext. All corpus data were exposed before this run.
