# Frozen keys against the Caboose

None of the three replay keys produces an equal head across
all copies in any column of the nine-eye seed or either
24-column alignment. The keys were used without refitting.

A fixed many-to-one translation could still map different
heads to the same plaintext symbol. Merging the heads
required to agree gives the finest such translation.

| Frozen key | Heads | Classes after nine-eye seed | Classes after either 24-column gap |
| --- | --- | --- | --- |
| B03 ordinary deck | 26 | 6 | 3 |
| Six independent banks | 77 | 53 | 24 |
| Two-eye destination lookup | 37 | 16 | 6 |

For B03, imposing either 24-column alignment maps at least
982 of the 1036 reads to one symbol. Exhaustively omitting
any two whole columns still leaves at most five classes and
one class covering at least 914 reads. This does not presume
a 26-letter alphabet. It quantifies how much symbol
distinction this particular key loses if the Caboose is
accepted as repeated plaintext.

An independent checker verified the three full physical
replays, rebuilt the alignment coordinates, and reproduced
the quotients by graph traversal. The two reservoir keys
start at raw 1; B03 includes raw 0. All 1036 cells were
previously exposed. The alignment is a hypothesis, and
this is not an exclusion of any entire cipher family.
Hashes are in result.json.
