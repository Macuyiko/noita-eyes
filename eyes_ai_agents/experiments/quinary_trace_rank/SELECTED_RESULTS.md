# Input-selected affine updates with one hidden coordinate

Three visible quinary coordinates alone fail the affine
rank test under the main windows. A fourth coordinate
is necessary for every tested shared direction chart.
The same rank bound occurs in the eight relabel controls.

An exact test of a fourth coordinate separates the charts.
With the main windows and repeat-only Caboose, three of
six normalized direction charts are infeasible even with
free resets and without requiring observed decoding.
The three other charts give hidden-state assignments with
shared raw-1 initialization and a unique next state on the
observed paths. This holds under both entry conventions.

Auditing unique input codes adds a further constraint:
equal source state and next eye must use the same input.
Merging those classes preserves affine compatibility for
all twelve repeat-only witnesses. They use 730 to 732 input
classes before trying to merge further. All 48 full-Caboose
witnesses fail one affine class after this merge. That does
not exclude other hidden-state assignments under full ties.
The witnesses give partial affine maps, without a small
input alphabet or a total decoder.

Every fitted class was checked by source and destination
row spaces. The first plant had unintended ambiguity from
distinct inputs and failed its control assertion. A revised
plant makes the input distinguishable by its visible
increment and passes the exact gate. The main results use
that successful plant, all 1036 corpus cells and pre-exposed
alignment hypotheses. Exact hashes and witness states are
in the three receipts.
