# Exact local deck rejoin checks for adjacent fixed anchors

Test N1193's raw-1 reset and adjacent two-anchor swap rule, with arbitrary
shared deck at each tested fork. It emits at a readable slot, swaps with
the fixed anchor assigned to that slot, then rotates right by one.
Readable slots are scattered, at most 37, and omit landing slots 1 and 2.
No plaintext equalities are used. At candidate joins require the two full
deck orders to coincide. Shared ciphertext after a fork permits decoding
from equal decks but does not logically require a join.

For E1/W1 check both early four-symbol divergences at raw 25 and 33, plus
their conjunction with the actual common bridge. For E4/E5 check the first
four-symbol divergence at raw 21 through the first three common cells, and
the single-cell divergence at raw 28 through its three common cells under
the hypothesis of an equal entry deck there. Check every candidate join
at offsets 0 through 3 from the end of each divergence. Record exact SAT,
provable UNSAT, cap, and first failure. An UNSAT excludes the proposed
join, not the broader shuffle. Full fits at local scope are compatibility
witnesses, not recovered roots. All target cells were previously exposed.

Encode physical transport in the co-rotating frame, with one fixed
head-to-anchor policy. Verify every SAT key with an independent physical
replay. Check the encoding against exhaustive tiny physical decks for
join and no-join cases. Use 16 CP-SAT workers and at most 12 seconds per
case. Where a verified join also reproduces further common cells with
the frozen key, record those observations separately. Sole analysis
corpus is data/corpus.json.
