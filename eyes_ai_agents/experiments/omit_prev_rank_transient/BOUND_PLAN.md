# Bound how long the initial slot disagreement can last

For each of the 15 tested rule recipes, examine H5 and W1S separately.
Require equal input ranks throughout a candidate initial segment and
different physical read slots at every step of that segment. Give
the passages arbitrary entry decks and arbitrary preceding-card
slots. Both decks experience the same position permutation at each
aligned step. Track anonymous slot origins and require the exact
ciphertext repeat patterns inside each prefix. The two entry label
assignments are independent. No whole-panel history is imposed.

The first unequal read determines both read slots and erases the
initial omitted-slot information. Enumerate its rank and orientation,
then follow only ranks between the two current omitted slots. Check
this reduction against an independent finite brute force on small
decks. Process up to 100,000 nodes per window and rule. Publish a
maximum feasible prefix length only on completion. A cap is
unresolved. This is a necessary bound on a startup transient, not a
target fit or an exclusion of the rule by itself. The target data
and window coordinates are exposed.
