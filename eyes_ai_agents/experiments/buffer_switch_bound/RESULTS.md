# N392. Switchable heads required by a single swap buffer

Under full139, P4 and P4_data, 36 equality groups each have a panel
in which their occurrences cannot all use one physical read slot.
This holds over all 82 possible initial buffer labels in each panel.
Their occurrences in E2 alone collectively use at least 35 physical
read slots. The bound is identical for all three policies.

The mechanism swaps each emitted slot with the same hidden buffer.
The next emission of a card must then use the slot that released it,
namely the one read immediately after its previous emission. A first
appearance starts a new read-slot path unless it is the initial
buffer card. Enumerating that single exception yields the read-slot
partition in each panel. The producer replays the corresponding
physical decks. An independent implementation builds the paths
from consecutive occurrences and reproduces every bound.

Any model that confines state-dependent reads to one fixed set of
physical slots must make at least 35 slots available to such reads
under these assumptions. The 36 groups need not be distinct
plaintext symbols. The number 35 is a lower bound for the read-slot
pool in this mechanism, not a plaintext alphabet estimate.
No gate restriction or common reset is used. The corpus has 1036
cells, with raw zero external to the deck body. All data exposed.
