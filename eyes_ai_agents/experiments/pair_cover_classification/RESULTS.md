# N746: the three full-S9 two-sheet pair covers

**All three covers are conditionally excluded under the same four selected
common-input/relative-action hypotheses.** This combines existing exclusions;
it is not a new independent ciphertext signal or a general nine-card exclusion.
No plaintext, key, or language is recovered. No solver was run for this check.

## Precise model and classification proof

Let S9 act on a 72-symbol carrier with an equivariant projection onto the 36
unordered pairs of nine cards, exactly two symbols over each pair. The main
68-label connected component must embed in this carrier; other output orbits
are separate. Require the action to extend to the full S9 action. These are
substantive model assumptions, not observations about the Eyes.

Fix the pair {0,1}. Its stabilizer B is S2 x S7: independently exchange its two
cards and permute the other seven. Its action on the two symbols over this pair
is a homomorphism chi:B->C2. Transitive covers correspond to nonzero chi:
the stabilizer of one sheet is the index-two kernel H in B, and the carrier
is the coset action S9/H. Conversely that construction supplies each cover.
The zero character gives two disjoint 36-symbol orbits, too small for the
connected 68-label component.

There are exactly four characters. The S2 factor supplies one bit. Adjacent
transpositions generate S7; their braid relations force all their images in C2
equal. Thus S7 supplies just one more bit, its sign. The three nonzero choices
give the following complete list, up to equivariant isomorphism of covers:

|Character on pair/complement permutations|Concrete action|Existing exclusion|
|---|---|---|
|pair sign|ordered pair (a,b) -> (p(a),p(b))|N739|
|complement sign|ordered pair, additionally reversed when p is odd|N744/N745 plus N739's all-even subset|
|pair sign XOR complement sign|unordered pair plus bit t -> ({p(a),p(b)}, t XOR sign(p))|N610 two-block certificate, replayed here|

These are all the cases, not three arbitrarily selected recipes. Their sheet
stabilizers have order 5040. The first fixes both distinguished cards; the
second is S2 x A7; the third consists of the even elements of S2 x S7.

## Replayed obstruction for the third cover

In the last action, t=0 and t=1 are two invariant blocks of size 36, possibly
exchanged by a relative action. N610 used exactly the same raw four windows:
E2[40:71)~E2[75:106), E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105), E1[34:50)~W1[34:50).
All positions are zero-based, header-inclusive, half-open.

Among labels 65,26,40, some two must share a block if only two blocks exist.
For each of the three possible pairs, congruence closure under the observed
partial maps and their inverses forces 68 labels into one block. This exceeds
36. The new set-partition implementation independently replays all three
closure certificates from the complete sole corpus and verifies exact equality
of the old maps and coordinates. No stronger historical Caboose constraints
are imported. Two blocks of 36 must not be confused with 36 blocks of two.

## Verification and limits

`run.py` checks all 128 generator-bit assignments against the stabilizer
presentation, recovers exactly four characters, and checks the three fiber
actions on all 10080 elements of the nine-card pair stabilizer. It exhaustively
checks 20736 action-law equations and transitivity of all three covers at n=4.
It hash-binds the reviewed N739/N745 result/audit artifacts; their previously
accepted proof certificates are reused, not claimed to have been rerun here.
All checks pass. The result records exact corpus/code/dependency hashes.

The classification argument supplies the n=9 completeness proof; small-n checks
are calibration, not extrapolative evidence for completeness. Full actual data
were previously exposed, and there was no fitting, control selection, or blind
evaluation. The original conditional exclusions retain their assumptions.

This does not exclude proper-subgroup covers that do not extend to S9,
additional independent hidden state, other carriers or readouts, or dynamics
without a constant relative action across each aligned passage. Merely choosing
a proper subgroup inside one of the three listed actions cannot rescue that
action: its elements were already allowed by the excluded model. Nor does this
result identify which common-input hypothesis, if any, is false.

The payoff is a precise stopping boundary: do not spend more solver time on
these same three full-S9 pair covers under these same constraints. A next test
needs a genuinely different justified action or independently motivated input
equality policy. The puzzle remains unsolved.
