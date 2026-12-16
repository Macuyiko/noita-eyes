# The first E1/W1 re-sync cannot restore the same deck

E1 and W1 share raw [1:25), then emit eight distinct labels across
raw [25:29). They match again in raw [29:33). With a common deck before
raw 1, unique forward decoding gives the same deck before raw 25.
For any rooted three-slot chart of the N974 form, the two four-operation
paths must end at different decks before raw 29. This holds regardless
of the card labels, the chosen initial deck, or the specific chart.

If the four matching cells in raw [29:33) use the same four operations,
the decks are still different at raw 33. Each common operation is
invertible. This rules out treating the first literal return as a state
reset under this model. The matching outputs can come from slots that
agree across two different decks.

## Why the four-operation result holds

Consider both four-operation words starting from one deck. If the final
decks are equal, the two words realize the same permutation. Look at the
union of their used operations. Because the attachment chart is a rooted
tree, this union has a leaf operation A whose head and tail are untouched
by any other operation in the union.

If both words use A, their first uses of A emit the same initial head
card. For disjoint output sets, only one word can use A. The other word
fixes both private slots, so the first word must also fix them. One, two
or four applications of A in a word of length four cannot do that. With
three applications, let B be the remaining operation. If B occurs
between the first two A moves and touches A's attachment, it displaces
the card that should return to A's tail. If it occurs between the last
two and touches the attachment, it displaces the card that should return
to A's head. So B is outside the triple or disjoint from A.

The triple cancels from the final permutation, leaving just B. The
first word emits B's initial head card at its B move. Now use the union
of the other word's operations and B. If B is a leaf of this union, the
other word must use it to move its private slots. Its first B move emits
that same head card. Otherwise choose a leaf C distinct from B. The other
word fixes C's private slots because its product is B, so C is another
neutral triple. The remaining move must be B and emits its initial head
card. In either case the two output sets share a label.

## Complete enumeration and audit

The fixed N1005 chart gives the same result. All 2,825,761 length-four
words were considered, of which 2,820,639 emit four distinct labels.
Within 22,439,323 pairs of distinct words with matching terminal
fingerprints, zero pairs match the first burst's disjoint output sets.
Every pair with a requested output pattern was compared by its exact
83-slot permutation.

The second observed burst, raw [33:37), shares label 26 across its two
words. Its local pattern has 51,096 same-permutation pairs if given a
common entry at raw 33. That entry is incompatible with a common
raw-25 deck followed by identical operations in raw [29:33). A full
joint trace for this second reunion was outside the test.

On the frozen N1203 fit, 65 of 83 slots agree before raw 29 and 57 agree
before raw 37. The matching ciphertext runs use different operations at
raw 32 and at raw 38, 39 and 49. These are properties of the fitted
trace. Whether any positions have the same plaintext remains open.

The independent audit replayed 48 saved examples, checked 52 leaf cases
and compared 39,624 same-permutation pairs over 105 small rooted charts.
The full corpus was exposed. Coordinates are zero-based and
header-inclusive. The first enumeration completed its counts and hit a
NumPy integer serialization error while writing the receipt. Converting
word IDs to Python integers before serialization fixed the run.
