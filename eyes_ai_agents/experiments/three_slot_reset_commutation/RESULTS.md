# Reset tests for the full 93-tie witness

## A two-card certificate for fixed fitted words

A replayed input word fixes the starting slot of every label that appears
in that panel, independently of how the unread labels are filled. For
the N1003 words the relevant initial slots are:

| Label | E2 | E1 | W1 |
| --- | --- | --- | --- |
| 66 | 69 | 45 | 45 |
| 80 | 45 | 41 | 11 |

Let A carry cards from their initial E2 slots to their initial E1 slots
and B do the same for W1. Starting at slot 69, A then B ends at 11,
whereas B then A ends at 41. Slot permutations that produce all these
decks from a common master therefore cannot be a commuting family.
This excludes different cuts of the same circular stack even allowing
an unknown ordering of its 83 slots, or powers of any one arbitrary
shuffle, for these fitted words. It does not exclude noncommuting
actions or other plaintext words.

The rooted chart has 10,080 automorphisms preserving move orientation
and allowing input renaming. At each slot the child moves are unordered;
a move's head and tail subtrees are ordered. Recursively multiply child
automorphism counts and factorials of equal child-shape multiplicities.
The count is attained by the independent 2-leaf and 7-leaf permutations
from N1003. Slots 69, 45, 41, and 11 are among the 65 slots fixed by
every automorphism, so even independent symmetry choices on the panels
leave the certificate intact. All reported noncommuting squares were
also verified directly against the saved decks and observed label sets.

For completeness, the exact pairwise minimum number of different slot
entries was computed over unread-label completions and every relative
chart automorphism. For each relative alignment count equal fixed
entries, compatible fixed/free entries with a label absent on the
other side, and the smaller of both-free slots and both-free labels.
These matches are simultaneously attainable. The resulting minima
range from 61 (E1/W1) to 76 (W3/W4) of 83. These minima are independent
pair comparisons. The count formula was checked against brute-force
completions on 150 tiny pairs. Independent per-panel renaming relaxes
any constraints imposed by ties, hence also gives valid lower bounds
when cross-panel ties must be preserved.

## Let all other panels choose fresh inputs

Keep only N1003's chart and exact E2 input word. E2 binds 62 initial
card slots. Search all 6,806 invertible affine label maps mod 83 for
each of the eight other panels. With transformed target labels
(a*c+b) mod 83, the common initial deck is free on the unbound slots
and labels. The other panel's entire input sequence is free; only one
other panel is tested at a time. Effective maxima are exact:

| Panel | E1 | W1 | W2 | E3 | W3 | E4 | W4 | E5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Longest raw-0 prefix | 19 | 19 | 23 | 16 | 27 | 16 | 17 | 16 |

Explicit decks, affine coefficients and input words for all eight
maxima are in max_witnesses.json. The literal DFS first reached 26 for
W3; a different setting reached 27 in the subsequent complete test.
The DFS initially capped on 411 settings. Independent forward/backward
trajectory filtering rejected all 54,448 target settings for the first
32 cells at the root, and accepted four transformed-E2 positive controls.
For each observed label, propagate reachable slots across legal moves.
At its emission require the head-to-tail edge; at other times forbid
that edge for that card. A backward pass eliminates moves lying on no
reachable trajectory. Domains only shrink by necessary conditions.
Split remaining input domains if needed. Singleton assignments are
checked for a consistent, injective entry-card map. To certify prefix
maxima, test one cell beyond the decoded lower bound for every setting.
One W3 setting survived 27 cells; it failed at 28. No unresolved cases.
Each fitted E2 deck completion may differ between panel tests.

A separate reset option starts every panel from the same master deck
after zero or one of its 41 input moves, treating the hidden move's
output as discarded. Undo each possible hidden E2 move on the E2
partial entry and apply each possible panel move, then allow completely
fresh input words. All 1,764 combinations per other panel fail within
32 symbols. All 24 physical one-move plants are accepted. This test is
separate from the affine test; the two reset operations were not composed.

Full sole 1,036-cell corpus previously exposed. Raw coordinates are
zero-based, header-inclusive, half-open. No independent plaintext
prediction, alternate E2-word exclusion or puzzle solution is claimed.
See audit.json for the exact input, witness, code and result hashes.

