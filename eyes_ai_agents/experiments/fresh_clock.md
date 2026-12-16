# One necessary disagreement under visible relabeling

Positions are raw, zero based, header inclusive. Use the same entry deck and
phase for every panel. Each input has one fixed read slot. The deck moves by a
fixed periodic sequence of position permutations with period dividing five.
Allow any history-dependent relabeling supported on the labels already emitted
in that panel. Every first appearance must be unchanged. An observed repeat
can have any previously seen label as its origin, but no unseen one.

For a proposed equality of inputs separated by 5d steps, the two unmodified
outputs are related by F^d, where F is the common five-step permutation in the
coordinates of the entry deck. This follows by composing five periodic maps
on the entry side of the prefix product. It requires no numerical meaning
for a label. A position move and a label permutation commute.

## Contradiction

Assume the following five input ties. Each linked output is new in its panel.
The two W1[55] ties yield F(43)=26 and F^6(43)=82.

| Donor | Other read | Required move |
|---|---|---|
| W1[55] | E2[60] | F(43)=26 |
| W1[34] | W1[64] | F^6(26)=67 |
| W1[64] | W1[94] | F^6(67)=37 |
| E2[40] | E2[75] | F^7(56)=37 |
| W1[55] | W1[85] | F^6(43)=82 |

The first three give F^13(43)=37. Inverting the fourth gives F^6(43)=56,
contradicting the fifth. Only the second link has direct repeat support.

## Why the masked answer is unique

With W1[85] blank, the later 37 at W1[94] could be a repeat if the missing
value were 37. Otherwise the first four equations still hold, and 56 has
never appeared before W1[85], so it would be output unchanged.

Try 37. The fifth equation becomes F^6(43)=37. W1[65] and E2[75] imply
F^2(6)=37, so F^4(43)=6. W1[40] with E2[45] and W1[70] gives F(47)=6 and
F^6(47)=68. Thus F^2(67)=F^9(43)=F^5(6)=68. The tie of W1[64] with
E2[74] now requires an origin of 68 for the repeated output 42. E2 has
never emitted 68. Hence 37 is impossible too.

This is retrospective. If ties involving W1 beyond 85 are withheld, 79
candidates pass this necessary screen. No transcription change is justified.

## Scope of the repair

Testing each individual tie removal from H1, H3, H5, W1S and H6 leaves only
W1[64] with W1[94] as a possible single removal. The stored physical replays
attain it for period dividing five under either header convention. They use
all 83 inputs and a large prefix lookup table, with no universal no-double
constraint. They are compatibility examples only. No such restriction is
established for input-dependent shuffles that move previously unseen cards.
The 60 repeat-supported ties all survive this particular conflict.

Run fresh_clock.py, fresh_replay.py, fresh_phase.py, fresh_audit.py in order.
The two fitting scripts need ortools. Solver witnesses can differ between runs.
The final audit independently replays the saved keys with a moving deck.
