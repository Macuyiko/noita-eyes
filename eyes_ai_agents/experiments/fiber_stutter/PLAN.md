# A row-dependent readout under the stutter hypothesis

An 84-cell state has equal-size fibers, with 83 distinct observed eye labels.
Each hypothesized relative map permutes fibers and can apply a different
within-fiber permutation in each fiber. Test every nontrivial divisor as the
fiber width. Freeze four windows from N306 and compare all four with the same
three long windows alone and the stutter alone. All target data are exposed.

For every pair of labels, propagate the assumption they share a fiber through
each observed map and inverse. A closure larger than the tested width forces
them apart. Try greedy cliques seeded by each label in order of descending
degree, and independently replay every emitted clique using set closure.
A clique exceeding the fiber count falsifies only this model and map policy.
Failure to find a certificate is unresolved. Budget four finite pair-closure
tables including a planted control, no optimizer. The positive control uses
shuffled 7x12 coordinates, random fiber-dependent moves, matched map sizes
and a missing cell. Verify the planted coordinates and check that no pair
actually sharing a fiber is forbidden at width 12. A 3-cycle on a 2x2 grid
checks the negative certificate. Policy ablations are sensitivity checks.

The follow-up uses exact equal-fiber occupancies and partial-map transport.
For the joint policy test only widths without clique certificates. Use one
CP-SAT worker and six seconds per case, and the same cap for the planted
case. Run the planted case both with its supplied labeling to check replay
and blind to check search capability. Validate any target witness by literal
edge transport and occupancy. UNKNOWN leaves the model open.
