# N126: exact exclusion of one numeric114-position wheel model

The training prefixes force38 pairwise-different input-ring positions. They
cannot be labeled with at most37 characters. This is an exact contradiction
under the frozen model, not a heuristic failure or a recovered plaintext.

Scope: fixed numeric0..82 increasing output ring; one unknown114-position input
ring with<=37distinct characters; shared reset, ordinary first symbols, strict
next-occurrence forward rule; every OBSERVED advance<=83. Any common input phase
is a rotation gauge. Output permutations/reversals, independently different
panel phases, other input lengths, or advances>83 are not excluded. N22's older
<=41-position bound remains unchanged. The N125 demo's output definition is
still unread and is not silently asserted to have83positions.

For each event the unique positive distance<=83 determines the input landing
position. Every strictly intermediate input position must have another character,
otherwise the next-occurrence encoder would stop earlier. These inequalities
produce a graph on INPUT RING POSITIONS0..113, not ciphertext labels.

| Scope | Raw cells | Inequality edges | Verified clique |
|---|---:|---:|---:|
| Primary training prefixes |688|6224|38|
| Separately labeled full diagnostic |1036|6429|38|

Each clique has703 literal raw-event pair certificates. The greedy search stops
at38 as frozen; no larger clique or chromatic maximum is claimed. All16 matched
N98 global raw-renaming controls also yield38 in both scopes. They preserve all
raw equality/motif structure, not numeric distances. This does not distinguish
actual numeric order from controls and supplies no discovery p-value. It does
not weaken the exact contradiction in the named model.

The retained source's literal114-position ring has37distinct characters and
maximum circular next-occurrence gap66. Thus that particular ring obeys the
<=83movement condition for any supported input character. This does not identify
the actual output alphabet, Noita construction, input key or plaintext.

Correctness gates and independent audit:

-4646 tiny physical cases/13938emissions over all binary rings length1..6,
  words length3 and output lengths2..7 where the move bound holds.
-128 seeded n<=8 graph comparisons against exhaustive maximum clique oracles.
-16 fresh given-key full1036 mechanical sources, K26/27/30/37,16576cells;
  every input position/movement agrees and every edge respects its true ring.
  These are necessity checks with supplied keys, not blind key recovery.
-Independent checker imports no producer. Literal pointer stepping and occurrence
  lists verify all34 graphs,23902 selected pair certificates and160284 certificate
  transports under all114common input-phase rotations, plus source gap records,
  input/control/source/key/code hashes and three damaged-certificate rejections.

The sole analysis corpus remains all1036cells, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Cipher positions are zero-based/header-inclusive/half-open; ring positions are
separately labeled. All target data was previously inspected. Prefix688/full1036
are retrospective scopes, not independent replications or untouched predictions.
No language fitting, cribs, external source execution, actual key or solution.
