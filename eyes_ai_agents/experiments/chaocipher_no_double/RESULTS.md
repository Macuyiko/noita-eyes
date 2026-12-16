# Universal no-doubles limit for the fixed two-deck shuffle

In the N28 83-card adaptation, the emitted left card stays
at the left head. The next right head is the former
clockwise successor of the selected input. Any adjacency
of two active input cards therefore allows a double with
the corresponding two inputs.

Tracking only active occupancy is enough. Relative to the
selected card, the right shuffle cycles positions 3 through
42, with the selected card held fixed in these coordinates.
Of the 41 rotational two-active configurations, 40 are
safe and one has immediate adjacency. Of the 1,107
three-active configurations, all reach adjacency. The
largest shortest distance is 40 moves. Any larger active
set contains a triple whose input choices drive the same
three tracked positions to adjacency, so it also fails.
The literal forward graph audit agrees and replays the
recorded 40-move route.

With common reset, treating raw0 as external, E1/W1/E2
have the same raw[1:25) prefix but three distinct outputs
at raw25. Unique decoding forces identical inputs and
state along the shared prefix, then requires at least three
available inputs at the split. Including raw0 requires at
least nine from the first outputs alone. Therefore the
fixed shuffle with a common reset cannot explain the
corpus if it guarantees no doubles for every input string.
The proof uses no plaintext tie assumptions. It leaves
the possibility of doubles being absent only on the actual
text open. All 1,036 target values were previously exposed.
