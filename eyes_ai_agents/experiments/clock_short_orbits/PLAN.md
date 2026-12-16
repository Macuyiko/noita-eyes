# Exact head needs of short clock orbits

Replace the single 83-cycle by an arbitrary permutation of
the 83 positions. The reset deck is still shared. Each label
belongs to exactly one orbit, and an orbit of length l needs
every occurrence of that label at time t to read its position
minus t modulo l. The alphabet is the sum of available
heads across orbits. No plaintext equalities, contiguity,
or language constraints.

For each length 1 through 22, compute the exact minimum
head count for a single orbit, allowing it to choose any
distinct l labels from the corpus. Enumerate cyclic head
sets in increasing cardinality and test perfect matching
between the l ranks and admissible labels. Rotate the head
set to a canonical representative. Cap a query at 40 million
head sets or 35 seconds, retaining only lower counts proved
impossible. Combine per-orbit lower bounds with integer
partition dynamic programming. That relaxation may use the
same ciphertext labels in multiple orbits. A physical deck
would require disjoint labels, and can only cost more.

Run both raw reset origins over the sole full corpus, with
all cells previously inspected. Validate on small direct
rank enumerations and two physically encoded mixed-cycle
controls. A standalone orbit witness must replay its whole
occurrence subset. No significance or decipherment claim.
