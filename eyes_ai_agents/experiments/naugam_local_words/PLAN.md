# N918 independent-window ciphertext pattern screen

For 83 cards, D33, right S8 and body K41, test whether each short ciphertext
word can arise from an arbitrary entry deck. This drops cross-window state
consistency entirely. A single impossible word excludes these exact parameters
for any initial decks, even separate panel resets. An allowed word only has
a local witness. N828 compares updates across pairs of short input words.
N832 analyzes a single three-cell return. Here the oracle uses all equalities
and inequalities in each individual longer ciphertext word.

Load all 1,036 target cells. Take every body-only window of lengths 5 through
10 with at least two repeated cells, group by first-occurrence pattern, and
evaluate each distinct pattern exactly once. Search lexicographic legal heads
on an identity slot-origin permutation. A fresh class may only read an
unassigned origin. At a repeated class its unique origin forces the head.
Stop at the first witness, exhaustion, or 200,000 recursive nodes per pattern.
Process patterns in length/lexical order with a 120-second between-pattern
guard per dataset. UNKNOWN never counts as an exclusion.

Run the same budget on all selected windows of each of the two frozen N913
sources before the target. Independent known-key literal encryption validates
every source input and provides true local witnesses. Check the oracle's exact
allowed pattern set exhaustively on a 5-card fixture for lengths 2 through 6,
including impossible patterns. Independently replay every returned witness.
If actual yields an exhaustion, require a separate complete enumerator on
that exact pattern before claiming exclusion. No guessed input equalities or
language. All actual data are exposed and there is no blind prediction.
Record input/key/code hashes and raw zero-based header-inclusive intervals.
