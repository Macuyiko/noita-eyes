# Alphabet size for a common start in the three-slot tree family

**A common entry deck requires at least 38 distinct input codes across
the nine messages. The particular N1003 chart would require all 41.**
These are necessary bounds. No assumption that the three plaintext
alignments hold is used. N1003's 37-code fit remains valid with nine
independent starting decks. The family here is N974: 41 disjoint
head/tail pairs on 83 slots with a spare, each actor emits its head
and cycles head to tail, tail to attachment, attachment to head.
The corresponding undirected slot graph is a tree. These results
do not extend to all GAK or XGAK mechanisms.

## Why a small alphabet splits the labels

Retain only the K moves that actually occur in the nine words and the
two tree edges of each such move. A slot touched by no retained move
cannot emit its starting card anywhere. Since every one of the 83
labels occurs and all panels start from the same arrangement, every
slot is touched. The resulting forest on 83 vertices and 2K edges has
exactly 83-2K connected components. A component with k active moves
has 2k+1 slots. Its k actors own 2k private heads and tails. Its one
remaining slot is its local spare. Each attachment is either that spare
or the head or tail of a parent actor. Any such component can therefore
be numbered parent-before-child. Every label stays in its component
throughout all nine streams, and deleting other components' events
preserves its complete local replay from one common local deck.

## Exhaustive component check

For each k up to four, select exactly 2k+1 of the observed labels.
Within a panel, each consecutive return of a selected label must have
another selected label strictly between the two occurrences: the emitted
card goes to its tail and cannot be read on the next local step. sets.cpp
enumerates all subsets meeting this condition. At an unhit interval it
branches on the first selected member of its available separator set,
excluding earlier members from later sibling branches. When all current
intervals are hit it chooses remaining optional labels by the same
first-member rule. Every admissible completion appears once. A trie of
the projected panel prefixes discards sets with more than k distinct
next labels after an identical prefix. The tree model is deterministic
when decoding from one common starting deck and has only k read heads.

physical.cpp then checks every remaining label set on every rooted
component shape up to input renaming. The 1, 3, 10, 39 shapes are
generated from parent-before-child attachments and independently counted
by unordered child subtrees with ordered head/tail branches. At the
next event of any panel, each legal emitting head either agrees with
a previously bound label or extends the shared injective initial-card
map. Try every legal choice and roll back on failure. An exhausted
tree excludes all starting permutations. Unread global labels cannot
intervene in a projected stream.

| Common start | k=1 | k=2 | k=3 | k=4 |
| --- | ---: | ---: | ---: | ---: |
| Raw 0, candidate label sets after filters | 0 | 11 | 22,446 | 4,229,182 |
| Raw 3, candidate label sets after filters | 0 | 20 | 30,901 | 5,955,890 |
| Feasible component sets, either start | 0 | 0 | 0 | 0 |

All runs finished without a node or time cap. Raw positions are zero-based,
header-inclusive, and ranges half-open. The full corpus of 1,036 cells and the combined raw-3 suffixes of 1,009
cells both contain all 83 labels. A common start at raw
1 or raw 2 leads to a common deck at raw 3 because every intervening
symbol (66,5 or just 5) agrees and each ciphertext symbol has at most
one decoding move. Thus the lower bound also applies to those origins.

Every component needs at least five actors (eleven slots), giving at
most seven components and K >= 38. Exactly 38 would require seven
components, at least four of them of size eleven slots. For the frozen
N1003 geometry an unused actor needs other active actors attached to
both its head and its tail, or a slot is inaccessible. Only actors 5
and 15 qualify. Omitting either or both gives a component with at most
two actors, which the corpus excludes. This establishes the 41-input
requirement for that chart independently of N1003's fitted words.

## A weaker reset assumption

Allow each component to start in an arbitrary independent internal
permutation on each panel while retaining the same set of labels in
each component throughout. Dropping the shared-deck trie filter and
testing all local charts with separate starting decks then yields
0 one-actor sets, 197 two-actor sets and 36,210 three-actor sets at
raw 0. Exhaustive disjoint packing permits at most four two-actor
components. For K <= 34 the component count and this limit already
exceed the available input budget. For K=35 the 13 components would
require four two-actor and nine three-actor components. Twenty-one
labels occur in neither catalogue. Thus even this weaker assumption
requires K >= 36. Independent unrestricted full decks, which may move
a label between components, need not satisfy this bound.

## Validation

Twenty-four planted small-corpus fixtures cross-checked the set enumerator
against direct enumeration of every subset; for k<=2 they also checked
every feasible result against literal permutations. A separate complete
83-card synthetic source uses a common start, exactly 37 actors, all nine
target lengths and all 83 output labels. Its eight known four-actor
components and its one five-actor component are physically accepted.
This full-size source is a membership control, not blind recovery of
all its words. An independently written slot-permutation enumerator
agreed on 159 sampled target candidates and all eight planted four-actor
sets. None of the 159 samples alone establishes the corpus exclusion;
that conclusion uses the exhaustive runs above.

All target data were previously exposed. audit.json pins the corpus,
code, controls and search receipts. The bound does not identify a
plaintext, reset rule or historical cipher.


## Constructive comparison

Keeping the N1003 chart, a common physical entry deck can replay all nine
raw[0:24) openings. This fit uses the previously exposed openings. It
does not continue to all nine complete panels. A second fit puts E1 and
W1 on the same starting deck for their complete 99 and 103 cells. Replace
only those two fitted panels in N1003. The resulting eight_decks.json
replays all 1,036 cells on the frozen chart with **eight distinct initial
decks, 37 input codes, and all 93 H1/H2/H3 ties**. The other seven panels
retain their N1003 words and entry decks. This reduces the demonstrated
upper bound on starting decks for that alphabet to eight. The minimum
lies between two and eight inclusive. The E1/W1 fit does not identify a
rule for the seven other starts. Bidirectional verification and input
hashes are in receipt.json.

The fits use disjoint slot groups on the chart and a single initial
card binding per group shared across the panels being fit. Prefix
trials had 18 seeds and 100,000 proposals per length, subject to slot
capacity. Pair trials had up to 24 seeds and 500,000 proposals with
gradually growing prefixes. Blind common-deck planted controls passed.
The W1/W2 pair search yielded no complete fit within this budget.
