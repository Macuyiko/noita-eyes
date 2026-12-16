# Endpoint moves fail even with free direction at every read

All 72 repeat-level tests of a fixed input bit XOR a clock,
previous-eye or emitted-eye bit were infeasible. The
physical clocked positive control passed.

The stronger relaxation lets each event choose its endpoint
freely and permits reading either endpoint. It retains only
the proposed equalities of read ranks. All eight framing,
gap and tie policies still fail, even without the universal
no-double requirement. The additional interior-head cases
also fail. Within W1, rank-only Caboose is compatible in this
relaxation. Within E2 it is infeasible for either gap.

A solver-independent count enumeration reduces the E2
failure to just raw64 = raw99, raw65 = raw100 and
raw68 = raw103. For each pair the front-origin and back-origin
rank ranges are disjoint, forcing matching prior move ends.
After fixing those six bits, group all remaining bits with
identical coefficients in the three rank equations. Every
attainable count is enumerated, with zero solutions. Each
two-pair deletion is feasible for the retained equations.
The first audit expected all four native core pairs to be
necessary. Exact enumeration found a removable fourth pair.

Thus if these three Caboose same-input assumptions hold,
an endpoint-only move cannot account for the Eyes with
fixed read heads, even with unrestricted direction changes.
The conclusion does not depend on a common initial deck,
read-alphabet cap or a particular clock. All corpus data
were previously exposed.
