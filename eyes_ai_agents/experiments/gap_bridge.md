# N2152. Continuous binary shuffles through the gaps

All coordinates raw zero-based half-open. All data previously exposed.
This is a construction with a retrospective continuation check. No language,
numeric card chart or West insertion is assumed.

Reuse the third N2151 local key's two permutations and 37 fixed classed
slots. Exactly one old slot moves identically in both shuffles. Every read
moves its card outside the 37 slots. Keep that key's eight core reads at
offsets 0,1,2,4,5,7,8,10. Enumerate a common slot pair at offsets -6 and
11 and all intervening five free lead classes, requiring the same emitted
card to return at 11 in at least three gap histories. The two early copies
use a common schedule from -10 through 11. Choose different late gap words.
Tie six suffix classes within each panel starting at relative 12 in E2 and
14 in W1. E4 and W4 share a class schedule. These are construction choices.

For a proposed schedule compute which entry slot each read accesses.
Connect cells by same input and by repeated output within each panel.
A root slot determines all reads in its component. Check consistency and
injectivity and greedily combine component options. Failure is inconclusive.
Replay by looking up observed cards in a physical deck, checking each input
and moving every card. A deliberately inaccessible first E2 label fails.

The first two fits at trials 136 and 154 of a 100000 schedule cap use
24 and 25 of the 37 available slots. They replay E2[35,98), W1[30,90),
E4[68,101), W4[71,104), 189 reads with all 60 repeat-supported ties.
One entry deck per span. No fitted prefixes or common root. The intervening
cells within each span use the same evolving deck without resets.

## Continuation after fixing both fits

Allow arbitrary completions for previously unseen labels. Track occupied
slots and positions of live labels. For a new label branch on each free
readable slot. For a known label follow its forced position. Discarding
dead label names preserves all future choices. First impossible raw cells

| Fit | E2 | W1 | E4 |
|---|---|---|---|
| 136 | 98, card 54 at slot 58 | 101 | 103 |
| 154 | 99, card 45 at slot 81 | 96 | 103 |

W4 hit the 100000 state cap at 107. A separate exact search branches
on binary classes over the 16 remaining reads and matches each new label
to a distinct entry slot consistent with all its reads. Both fits admit
W4 through 120, checked by replay with completed decks. This uses the
suffix to fit unused placements. Neither fit generalizes to all four tails.
This excludes only those fitted trajectories with those heads and rows.

Run python -B experiments/gap_bridge.py then python -B experiments/gap_tail.py.
Companion JSON files contain hashes, fits and continuation results.
