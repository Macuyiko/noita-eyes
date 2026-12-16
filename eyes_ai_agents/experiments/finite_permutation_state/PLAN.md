# State count without linear or deck structure

Use deterministic locally reversible readout and an
input-selected permutation of a finite hidden state set.
One common starting state is imposed, with raw0 included
or external as separate cases. Tied inputs are the
registered and Caboose hypotheses, not observed plaintext.
Evaluate either gap, with full registered and trimmed
policies (drop both E4/E5 overlaps and first cells).

At two occurrences of the same input, equality of their
entry states is equivalent to equality of their exit
states. Unequal outputs require unequal entry states.
At two occurrences of the same ciphertext symbol,
equal entry states imply equal exits by deterministic
decoding. Collapse states reached by identical literal
prefixes. Propagate pairwise disequalities under those
rules and compute an exact largest clique. A clique is
a certified lower bound on hidden states. No transition
table, input alphabet cap or plaintext needed.

A positive plant uses an arbitrary five-state
permutation per input and a different readout bijection
in each state, with shared reset and the same ties.
Verify graph propagation independently. Then use the
finite transition/readout constraints to test physical
key feasibility at the bound and two states above it,
30 seconds per case. Full corpus previously exposed.
