# Complete scan of simple fixed-direction tables

Use arbitrary common 83-symbol order, contiguous read window, common reset,
and two opposite fixed rotations. Scan S=21 through 40 at the maximum legal
width K=S, in both framings. Magnitudes 1–20 are covered by N1195 and (41,42)
at its maximum width is covered by N1081. Every narrower fixed table of the
tested types extends to a table at K=S without changing its old reads.

The table classes are all sign sequences with at most two changes from
one slot to the next, and all periodic sign sequences of period at most
six. Enumerate exact distinct tables and quotient their proven symmetry
under reversing slots and inverting signs. Use 16 rounds of the whole-
corpus chart/phase support relaxation per table. A surviving table is
unresolved. If every table of a class fails, the physical model in that
scope is excluded. No time caps or exact key requests are added.

For each framing and two widths, generate one control of each class with
the observed prefix topology and arbitrary shuffled wheel. Carry out the
same scan and verify the true physical table, up to the symmetry, retains
its chart. Check the rejection reasons and one representative exclusion
per setting using independent set propagation. No target data are new.
The only target corpus is data/corpus.json.
