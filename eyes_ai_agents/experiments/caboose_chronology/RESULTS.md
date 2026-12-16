# Same-hub Caboose moves under full panel chronology

A move swaps one selected head with a single common hub
and emits the card taken from the head. Entry decks for E2
and W1 may differ freely. The panels each replay with no
Caboose ties. The two distinct extra moves also replay with
the older four-independent-entry-segments assumption.

With full panel chronology, none of the 24 Caboose columns
can identify even the two E2 heads by themselves. The same
is true of the two W1 heads in every column under either
gap. This includes columns after the first, so interpreting
the first column as an entry read does not repair it. Tying
either skipped head across the W1 copies separately also
fails. All 26 ties would have to be dropped. A repeated head
inside the first W1 gap is already incompatible independently
of all cross-copy ties. Results agree with raw0 included
and with it treated as external.

A card emitted at position s sits at the hub until the next
move, which deposits it at that move's head. If it next
appears at t, that same head must be used at t without being
used again in the intervening positions. These constraints
use emissions outside the isolated passages. For instance,
tying E2 raw 45 to raw 80 forces a card to be emitted at both
raw 31 and raw 80, where the visible labels differ.

The independent checker uses symbolic cards and tests each
individual tie. It verified all 104 column cases, the four
repeated-gap cases, no-tie per-panel compatibility, and literal
replay of the two local witnesses. Repair search completed
within the budget. The first negative control used a tie
that could reuse the unseen initial hub card. A corrected
fixture and a head-allocation fix for independent panels were
made before the completed target run.

The exclusion applies to fixed heads swapping with one
unchanging hub under complete E2 and W1 chronology. Extra
hub slots, changing hubs, and heads that depend on state
are outside this test. The observed Caboose ciphertext
repeats remain as measured. Full 1036 cells loaded and
previously exposed. Zero-based, header-inclusive coordinates
and exact input/program hashes in result.json and audit.json.
