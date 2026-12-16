# Turning the paperclip by the input plus a constant

All nine panels raw[1,end), zero based header inclusive. Use the same
83-card circle, hide the preceding output and read the h-th visible
card clockwise, h in 0..81. Advance the origin by h+1+T modulo 83.
This covers every additive offset. The initial hidden card is the
header. The test only needs the 60 repeat-supported equality hypotheses
from fresh_inputs.policies(data)[1]. All data were already exposed.
The circle can be arbitrary, input indices need not be consecutive, and
the algebra does not require the panels to start at the same origin.

## One bit of memory

Let b be 1 if removal of the preceding card pushed the read one slot
farther, so the physical index is h+b. Immediately after the turn the
new hidden card is at position (82-T+b) mod 83 relative to the next
origin. If T=0 the next clockwise output gap is always the next h+1.
This fails at E4[68] and W4[71]. Both have predecessor 26 and are tied,
but display 79 and 63.

For T>0 put u=82-T. At read i the preceding card has position u+b[i-1].
Every h<u produces b[i]=0 and every h>u produces b[i]=1. Only h=u
can propagate a difference, by flipping the bit. It gives clockwise gap
1 or 82, so consecutive uses return to the same card after two reads.
Reflecting the circle sends h to 81-h and T to -T mod 83, leaving
1..41 to check. The initial origin is reflected as well.

For rank function r, output y with predecessor x and clockwise gap d,

    d = r[y]-r[x] = h-u + b[i]-b[i-1]   (mod 83).
    b[i] = 1 exactly when d+b[i-1] <= T, taking d in 1..82.

These facts hold from raw 2 onward. The earliest constrained cell is
well past the header. In particular equal heads imply equal differences
of adjusted positions r[y]-b[i]. This gives linear equations over the
field of 83 elements with binary unknowns as well as ranks.

## Elimination

Eliminate only the rank columns. Keep short residual equations in bits.
Whenever two ranks have the same coefficients on the remaining free
ranks, their difference is a known linear form in bits. It must be
nonzero. For short forms (sum of absolute coefficients below 83) this
can be checked over integers. Multiplying by three modulo 83 sometimes
gives shorter representatives. Omitting long constraints is a relaxation.

For a tied group, either its common head is u and all bits flip, or all
outgoing bits agree. Within such a group the two incoming bit values
give distinct gaps (one apart for ordinary heads, 1 and 82 for u).
Thus identical bigrams have equal incoming bits and bigrams agreeing
at exactly one end have different incoming bits.

The first infeasibility check establishes that at least one of the
following tied groups must use u. The groups were selected by exploratory
constraint removal, with no held-out claim.

| Group | Raw coordinates |
|---|---|
| 4 | E2 49,84 and W1 44,74 |
| 8 | E2 55,90 and W1 50,80 |
| 25 | E2 35 and W1 30 |
| 27 | E2 43 and W1 38 |

For each case add a zero adjusted gap for a representative, eliminate
again, then use the threshold inequalities on all gaps determined by
the bits. If the preceding bit is unavailable use only d<=T or d>=T.
Each of the four cases fails separately. Additional uses of u are
allowed in every case. The five solver results are INFEASIBLE.

## Reproduction and limits

    uv.exe run --no-project --with ortools python -B experiments/clip_project.py
    uv.exe run --no-project --with ortools python -B experiments/clip_project_check.py

The second script checks the split and executes 42 positive physical
simulations plus their reflections, covering all offsets, with random
input indices tied at the same 60 coordinates. The 41 positive-T cases
also pin the true bits and special groups and check feasibility. These
are checks of necessary conditions. No independently checked UNSAT
proofs. See clip_project_check.json for version and hashes.

Earlier direct models clip_linear and clip_offset timed out at 45 and
75 seconds. Neither is used in the proof. This result leaves general
input-dependent shift tables and weaker plaintext policies open.
