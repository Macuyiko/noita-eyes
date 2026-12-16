# Two homophone tables keyed by the previous eye direction

Select one of the three digits of the previous raw trigram and
partition its five possible values into two states. For a fixed
partition, each (state, raw eye) has a static plaintext meaning.
The decoder updates its state using that raw eye. The encoder must
be able to express any meaning in either state without emitting
the previous eye again. The transition law and two-table readout
are deliberately simple.

Test all 45 nontrivial partitions up to naming the two states.
Use the 85 early equality hypotheses, add either later flank, and
then add both. They are fixed by N1135, with all ties beyond raw 1.
Both first-symbol treatments therefore give the same predecessor
state at every tested position. Measure the exact maximum number
of universally encodable meanings. To avoid selecting on W4/E5,
also freeze the partitions maximizing early capacity and report
how many reserve equalities the early components alone imply.

Use two identical-shape physical controls with fresh charts and
all the same plaintext alignments. Both use 27 meanings and
choose raw symbols without adjacent doubles. Also test the first
two N770 controls with exactly the same masks and tie hypotheses.
Use exact integer packing of a finite inventory of component
profiles, with at most three seconds and 16 workers per distinct
inventory. Any timeout remains unresolved. The Eyes and these
alignments were previously examined.
