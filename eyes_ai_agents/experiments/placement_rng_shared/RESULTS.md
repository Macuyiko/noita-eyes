# Corpus-wide limits on distinct future draws

With raw0 external, a shared reset must give the same
post-66 state across the nine panels. The exact prefix-tree
scan tried all 25,873,297 states in that bin and found zero
states with every decoded ordinal at most 80. The tree has
918 unique nonempty prefixes. Under its traversal order the
last four seeds disappear on reaching E4 raw91. No plaintext
ties are used for this exclusion. State intervals and all
prefixes were independently reconstructed.

A separate scan removes both the reset assumption and the
alphabet cap. It starts at any state compatible with W1
raw40 and permits all 82 ordinals. The first four proposed
same-input pairs at raw (41,71), (42,72), (43,73), (44,74)
leave 316,278, 3,809, 48 and zero states, respectively.
These pairs survive both gap choices and trimming. This
exclusion is conditional on those four Caboose equalities.
The independent audit uses mark arrays in place of bitsets
and enumerates the entire state interval again.

Known-state nine-panel and repeated-input plants and small
literal scans passed. The recurrence's period was also
checked, ensuring every bin is eventually available.
Numeric binning and advancing to the first target occurrence
are common to both tests. No cipher key or plaintext was
recovered. The 1,036 corpus cells were already exposed.
