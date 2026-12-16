# N391. Shared swap buffer

The compact shuffle emits a read slot and swaps it with the same
hidden buffer slot. It forbids immediate repeats and makes a
specific prediction. After a card is emitted, the next read releases
it into that read's slot, where it waits until its next emission.

All 32 previous-eye switch candidates fail under full139. For every
candidate, six panels each independently reject all 82 possible
initial buffer labels. The local enumerator also constructs and
physically replays the read-slot paths before imposing equalities.

A simpler certificate independently excludes the mechanism under
full139, P4 and P4_data. All three put E1 raw 40 and 68 in one
fixed-read group in the tested models. These are the first body
appearances of 47 and 71. A first appearance after the first body
read must use a previously unread slot. Once a slot has been read,
its replacement is a previously emitted card, with just one
exception for the initial buffer card. That card goes into the
first read slot. Thus both positions cannot read the same slot.
The certificate allows arbitrary starting decks and alphabet size.

Replacing the buffer with a FIFO queue of depth at least two also
fails. The card cannot be emitted until at least depth+1 reads
after its previous emission. W2 raw 21 and 23 both emit card 12.
This excludes the fixed-depth FIFO extension, not multiple hidden
slots with other update rules. The single-buffer certificate also
leaves open a switch that applies to the E1 group. All target data
were exposed. Raw zero is outside the deck body in this test.
