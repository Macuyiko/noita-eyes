# All affine warm-up decks fail the compact affine R3 test

**The Eyes reject this version of a hidden warm-up at every read
width through 75**, even if adjacent doubles are avoided only by the
message. This uses a common deck reset and both first-symbol framings.
It covers every hidden word length, because the search allows every
affine starting order rather than enumerating possible words.

Start with deck `0,1,…,82`. The ordinary move reads the old deck at
`j+s` and the trigger reads it at `u*j+v`, modulo 83. Composing
either move with an affine deck leaves an affine deck, so any
warm-up produces a deck of that form. The 6,806 affine starting
orders form a superset of the reachable orders for each rule.
We test every one of the 564,898 rules, including zero stride
and zero trigger offset. Head zero triggers and other readable
heads use the normal move. Reducing width only removes allowed
head values, so a failure at width 75 covers every smaller width.

| Framing | Longest E1 prefix at width 42 | E1 fits at width 75 | Full fits at width 75 |
|---|---:|---:|---:|
| Raw 0 emitted | 28 of 99 | 192,194 | 0 |
| Raw 0 external | 27 of 98 | 203,739 | 0 |

At width 42, E1 alone rejects the complete family. That part
also excludes separate affine warm-ups per panel, since no
affine starting order works for E1. At width 75 the exclusions
use a common reset. The best joint branches traverse only
270 or 267 cells in panel order before an out-of-window read.
There are no plaintext equality assumptions or language scores.

The first enumeration uses the first two E1 ciphertext
symbols and loops over their two read heads. For a fixed rule
each head pair fixes two initial positions, hence fixes the
affine order uniquely. The independent implementation directly
enumerates the multiplier and first head, then advances the
forward affine deck. It reproduces every rule's maximum
E1 depth and count at width 42 on all four datasets. The wider
run uses the latter exact method and checks all later panels
for every E1 survivor.

Both controls start from numeric order and perform 37 or 50
warm-up moves with at least one trigger. The width-42 searches
recover each exact rule and starting order uniquely on seven
training panels, and reproduce all 466 held-out selector inputs
across the two controls. The independent audit replays 2,063
control cells and checks 2,259,592 per-rule records at width 42.

All 1,036 Eyes symbols were loaded and already exposed.
Coordinates are zero-based, header-inclusive and half-open.
The exclusion concerns numeric starts, affine ordinary and
trigger moves, and the specified R3 read rule. A nonaffine
warm-up, a different numeric chart, or widths above 75 with
incidental absence of doubles are outside that scope. No
plaintext or historical key is claimed.
