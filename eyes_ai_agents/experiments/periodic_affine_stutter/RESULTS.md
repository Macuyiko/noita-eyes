# How much reversible linear state does the E1/W1 stutter require?

At raw 36, E1 and W1 emit 26 and 20. They then emit the same 13 symbols at
raw [37:50). Test two separate equal-input hypotheses, E1/W1[36:50) and
E1/W1[33:50). The wider window includes four different outputs followed by
the same 13 agreements. The corpus is previously exposed. Every index is
zero-based and header-inclusive, with half-open intervals.

At each tick with clock phase r, assume

```text
x_next = A[r] x + B[r](input)
q[r](ciphertext) = C[r] x + g[r](input)
```

The two panels have the same phase at corresponding ticks but can have
arbitrary, distinct entry states. Each A is invertible, and each q is
injective. B and g can be arbitrary functions, and the state and readout
can have any fixed dimensions over any field. The dimension bound is on x.
An update matrix or readout slope selected by plaintext or state is outside
this scope.

With equal inputs, both additive terms cancel on taking the difference.
Sampling at intervals of one full period gives a single invertible
transition M over the sampled phase and a fixed readout C. If the state
dimension is d, the characteristic polynomial of M gives a recurrence of
order d for every coordinate of the readout difference. Its constant term
is nonzero by invertibility, so d consecutive zero samples force their
predecessor and successor to be zero. Injective q makes this test depend
only on which outputs agree. For example, at period 2 raw 35 differs
and raw 37, 39, 41, 43, 45, 47 and 49 all agree, requiring dimension at
least 8 if [33:50) is an equal-input window.

| Clock period | Minimum dimension for [36:50) | Minimum dimension for [33:50) |
|---:|---:|---:|
| 1 | 14 | 14 |
| 2 | 7 | 8 |
| 3 | 5 | 6 |
| 4 | 4 | 5 |
| 5 | 3 | 4 |
| 6 | 3 | 3 |
| 7–8 | 2 | 3 |
| 9–13 | 2 | 2 |
| 14–16 | 1 | 2 |

For all 32 window-period cases, the table gives the exact minimum for replay
of these two local traces in this class. The lower bound uses only
equality and inequality and holds over any field with a suitable chart.
To attain it, use the literal chart over F83. Solve for a single recurrence
shared across phases with a nonzero constant coefficient. Use its
companion matrix once per period and identity at other ticks. Initialize
W1 at zero and E1 at the first basis vector. Each phase's readout row
contains the first d differences of the trace, padded with zeros as
needed. A shared additive input supplies the W1 sequence, so both outputs
are uniquely invertible for the input given the state. Every value and
inverse update is replayed. These entry states and drives were fitted
locally. A full cipher would need to generate its states from the
openings and explain the chosen inputs without fitting them cell by cell.

The receipt also gives the minimum number of unequal input cells needed
to invalidate the displayed zero-run certificates, separately for each
excluded dimension. One input exception can hit all the certificates
within either window. For example, with a fixed two-register transition the
sole exception must be at raw 36, 37 or 38 in [33:50) to evade this test.
Hitting all certificates does not prove that a model with the exception
exists. The bound retains phase-specific slopes and arbitrary additive
input functions. It also makes no assertion about the identity of the
aligned historical inputs.

The finite budget was periods 1–16 and these two exposed windows, with no
held-out prediction or language fitting. Controls covered 64 generated
traces with dimensions 1–4, 64 sharp constructions, 64 incompatible longer
zero tails and a singular one-register update to check the role of
reversibility. This augments N510's fixed linear recurrence results and
N596's literal quinary coordinates, using the N972 stutter observation.
