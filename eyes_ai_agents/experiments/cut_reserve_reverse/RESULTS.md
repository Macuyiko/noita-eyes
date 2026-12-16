# Cut plus optional full reserve reversal

This tests the full-reserve version of the cut-and-reverse proposal.
The 1,722 cut/window pairs all send every read slot into the reserve
before the optional reversal. This guarantees no doubles.

| Framing | Repeat gaps possible | Per-panel reset matching | Common reset matching | Minimum K with common reset |
| --- | ---: | ---: | ---: | ---: |
| Raw0 included | 574 | 574 | 530 | 9 |
| Raw0 external | 574 | 574 | 562 | 4 |

For each card, its initial-slot domain is obtained by propagating
backward from all observed read times. At other times it can be
anywhere, including a read slot that was not selected. The common
reset check intersects the nine domains for each card and requires a
one-to-one assignment to initial slots. A passing match can choose
different cut/reversal histories for different cards. It therefore
does not supply a physical key or show that fixed input classes exist.

The first implementation incorrectly required a card to be out of
the read window whenever it was not emitted. A known physical plant
caught that before any target run. The corrected relaxation retains
the true initial positions in all 15 planted traces. The initial
uncached run was interrupted after the raw0-included case. Caching
the inverse step and using a free slot first in augmenting-path
matching reproduced that case and completed both framings. The
global relabeling control reproduced the exact survivor lists.
An independent literal implementation checked every inverse step and
the repeat-gap counts. The slot matching counts come from the producer.

All 1,036 target cells were exposed. Positions are zero-based and
header-inclusive. Corpus and code hashes are in the JSON. This rules
out the rejected parameter pairs for the specified model and framing.
Shorter reversal intervals and models without the automatic no-double
requirement are outside this screen. No plaintext or key was recovered.
