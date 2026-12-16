# Two W1 pairs suffice for the endpoint contradiction

The smallest core found uses just W1 raw60 = raw90 and
raw61 = raw91 as proposed input equalities. Both are
retained Caboose columns in either gap variant. A separately
encoded linear model restricted to W1 raw[20:92) is
infeasible with both pairs. Each pair alone is feasible
in that local relaxation. This local result is independent
of the raw0 framing and initial deck order.

Greedy deletions also found a three-pair E2 core shared by
the registered and Caboose sets, and an eleven-pair E4/W4
core. The native solver found each saved core infeasible and
each one-pair deletion feasible in the raw1/gap11 test.
These are inclusion-minimal cores for that encoding, not
proven minimum cardinalities across families.

The local W1 check uses an independently reconstructed
rank formula and the same CP-SAT solver. Alternative Z3
encodings reached their caps on some cores, so they do not
supply a second-solver proof for those cases. The full corpus
remains the sole input, with the explicitly bounded local
slice used as a necessary test. All target cells were
previously exposed.
