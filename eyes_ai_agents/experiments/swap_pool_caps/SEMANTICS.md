# What the certificates prove

The symbol labels in these graphs are reconstructed INITIAL physical slot
labels, not raw ciphertext integers as plaintext or inferred letters.
Under a common arbitrary initial deck C, label slot r by C[r]. Swapping a
selected slot with one fixed pivot changes card locations, but not the slot's
letter/class assignment. N173/N174/N175 normalize exactly to such carrier
labels under their respective pivot and framing rules. The independent checker
instead follows actual lists of cards and inverse position lookups, using an
arbitrary nonidentity C, to derive all candidate streams.

Suppose two active slot labels a,b belong to one plaintext class's pool P.
If successive uses of P cycle through each member once in a fixed order, deleting
every member except a,b from that cyclic stream leaves alternation. Per-panel
arbitrary cycle order and phase do not weaken this condition. Seeing equal
adjacent values in the projected stream therefore proves a,b cannot share P.
For N173 the pivot changes with the panel header. Its pool may first remove
that pivot. The test skips the panel if either tested member is the pivot;
otherwise the deletion argument still applies. This avoids treating a missing
unavailable homophone as a contradiction.

If every round independently shuffles all members of P without replacement,
projecting each complete round onto a,b gives either ab or ba. The initial
partial round may contain0,1 or2 of them. Thus the projected stream must admit
one of two pair-block offsets, ignoring a possible final partial pair. Equal
neighbors at an even projected index forbid offset0; equal neighbors at an odd
index forbid offset1. Both obstructions must be IN THE SAME PANEL, because each
panel's initial offset is arbitrary. This pair condition is necessary, not a
sufficient condition for a larger valid pool or a shared full partition.

An incompatibility graph has an edge exactly when one such panel supplies a
pair obstruction. A set of31 mutually adjacent labels cannot be placed in30
disjoint classes: each requires a distinct class. Singletons, unbounded pool
sizes, unobserved extra labels and arbitrary plaintext order cannot repair
that pigeonhole argument. It is a lower bound, not a recovered minimum.

N174 leaves a common initial top u unknown. The checker explicitly considers
every u in0..82, using its own physical initial deck with top u. A31-clique in
each branch therefore excludes the specified <=30-class fixed-cycle model
without estimating u, language or plaintext. Merely failing to recover a key
would not justify this claim. N173 and N175 have their separately checked
pivot/state interpretations; their certificates do not validate those roles.

The reshuffle graphs produce smaller cliques. Those lower bounds do not prove
that30 pools suffice. No complete pool-family enumeration, coloring/partition
witness, dual proof, frozen suffix key or meaningful plaintext is produced.
Their result remains UNKNOWN. More general random homophones, changing pools,
extra rotations/swaps/updates, different framings/readings and >30 classes are
outside this exclusion. N119 raw fixed-cycle and N120 raw shuffle results are
not rewritten by applying a different transform here.

One common global relabeling transports physical decks, pivot labels, pool
members, graphs and certificates. The checker reconstructs its graphs physically
and verifies every transported edge. The greedy tie order can change clique
sizes under relabeling; both views receive the same bounded search. Invariance
is a mechanics control, not a statistical negative or an independent replicate.
