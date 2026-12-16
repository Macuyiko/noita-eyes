# Use the first separator to split the panels into two shared decks

For each surviving first-separator history, split panels by the parity
of the first word length. Within either group, the model applies the
same arbitrary deck update and resets the word position to zero.
Search all four-label second-separator sets within that group.
Allow a consecutive separator to use phase one if phase zero is the
previous ciphertext label.

After a separator, an avoid-previous displacement may persist through
the initial run of one letter. Bound its possible length by the observed
two- or three-slot cycle starting from the previous ciphertext label.
Ignore residue constraints on this entire possible prefix. Keep all
ordinary-label residue and capacity constraints thereafter. The test
is a relaxation, so an exhausted group with no survivor eliminates
the corresponding first-separator history. A surviving group need
not have an exact joint key.

Check both planted controls against their true second boundaries.
Run one exhaustive four-label pass per distinct parity group, stopping
on the first compatible second assignment. Memoize groups shared
by different first histories. Report how many original histories
survive and whether the first-word bounds change. All Eyes data is
already exposed.
