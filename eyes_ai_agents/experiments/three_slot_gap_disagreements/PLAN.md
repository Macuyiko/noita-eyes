# How many intervening reads must differ?

Use the exact 52/52/52 N1206 encoding without full-body projections.
Keep the fixed chart, shared raw-1 reset, frozen 24-operation opening
and both literal E1/W1 runs tied. Positional ties at the start of any
candidate common stretch are consequences of the selected equal moves.
Use these consequences to propagate the physical constraints.

Maximize the count of shared operations in raw [33:37). Check the
same-mask N1206 plant first, with its full 52-cell fit as a hint. It
must achieve all four. For the target, the audited N1205 witness
supplies one shared operation and N1206 proves that at most three
can be shared. Use the N1205 deck as a hint. Run with 16 workers,
30 seconds for the plant and 150 for the Eyes. Save any feasible
solution and the integer solver bound. If the target reaches three
ties, it is already optimal under the established upper bound.
Do not treat a time limit as an exclusion or infer a specific
position from an optimal witness.

Audit every returned deck and all equality flags on exact replay.
All target data is exposed. Constraints never impose H1 or assert
plaintext identity. The question is conditional on the tested chart,
opening, and three-panel horizon.
