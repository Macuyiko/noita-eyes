# Fixed hidden linear state needs more than three registers

Consider a shared linear state transition A over F83,
arbitrary per-panel initial state, and output order q:

    z[t+1] = A z[t] + B(u[t])
    q(c[t]) = C z[t] + g(u[t])

The functions B and g may be arbitrary. The only
readout condition used is that q maps distinct eye
labels to distinct values. On an uninterrupted
equal-input run, the B and g terms cancel between
two copies. The resulting output differences obey
the characteristic recurrence of A. No history
before the run or across the W1 gap is needed.

All 6,889 second-order tap pairs are excluded by
either Caboose gap alone or the registered windows
alone. The two physical controls recover their
true tap pair (17,29) as the only survivor, while
their alphabet orders are still underconstrained.

All 571,787 third-order recurrences are excluded
by the 210 equations common to both combined
registered+Caboose policies. A weaker test drops
both overlapping E4/E5 windows and treats the
first cell of each retained window and of Caboose
as entry context. Its 138 equations common to both
gaps still exclude every third-order recurrence.
The two remaining registered windows are E2/E2
and E4/W4.

Every excluded coefficient tuple has a saved pair
of eye labels it forces to the same q value. An
independent verifier rebuilds the raw-coordinate
constraints and substitutes q[x]=0 and q[y]=1 for
the named pair. It verified all 571,787 contradictions
in each third-order test. A known three-register
physical control passed its true recurrence.

The coefficient-free cancellation search found
first-order contradictions in the joint policies
and their intersection. The strongest certificates
were independently summed from their raw windows.
It supplied no exclusion at larger orders.

Thus any model of the stated form honoring either
trimmed joint policy needs state dimension at least
four. This is a necessary bound. Nonlinear state
transitions, input-selected transition matrices,
other fields and alternate alignment hypotheses
remain open. No key or plaintext recovered.

All 1036 previously exposed cells loaded. Raw
zero-based header-inclusive half-open coordinates.
Equations, certificates, inputs and scripts are
hash-bound in the result and audit files.
