# Check the boundary by branching on head sets

Independently test the 50-head exclusion in both raw
framings, branching on sets of allowed heads rather than
assigning ranks to labels in sequence. For an unsatisfied
label, one of its remaining complete translated patterns
has to be included. If every label has a rank but matching
fails, use the reached Hall-deficient labels. A solution
must give at least one of them a rank outside its current
neighbourhood. Deduplicate unions, memoize exhausted sets,
and keep the anchor label at rank zero.

Use the same tiny complete permutation oracle and verify at
least one shuffled positive fixture. Give each target up
to 3 million head sets or 65 seconds, up to two workers.
Run the same exact ranked solver at caps 51,52,53,54 with
20 billion placement tests or 110 seconds in parallel.
Record caps separately and replay any full target key.
