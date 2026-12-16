# Reversible two-tap feedback under the alignment hypotheses

Let q be an arbitrary permutation of the 83 eye labels
into F83. Decode each read after two initial values as

    u[t] = q[c[t]] - a*q[c[t-1]] - b*q[c[t-2]].

The recurrence is reversible from those first two values.
Every one of the 6,889 tap pairs forces two q labels equal
under either Caboose gap alone or the registered windows
alone. The same holds for both combined policies.
The actual two preceding ciphertext symbols are always
used, including skipped W1 cells when in the history.
The skipped reads have no equality ties.

Independent affine-gauge elimination reproduced all
exclusions. Each of the two plants leaves just its
true taps (17,29) in the collision screen, and its
supplied permutation satisfies all equations. Their
remaining nullspaces are dimensions five and six, so
the plants do not establish unique ordering recovery.
The initial plant generator's set iteration was sorted
and the full evaluation rerun for reproducibility.

Allow one lag to use any lookup table, with the other
still a scalar multiple of q. Neither lag choice nor
any of its 83 scalar values can fit either combined
alignment policy. Each policy in isolation retains
necessary survivors under this intermediate model.
Independent rank checks verified the projected ranks
and all 664 forced-equality certificates recorded
across the actual and planted screens.

Allow two arbitrary lag tables and both combined policies
admit exact reversible keys. Eliminating the tables
leaves eight equations on q in each case. Native CP-SAT
timed out on those cases, but sampling free order
variables and solving the pivots gave literal witnesses.
Both fitted keys use all 83 input values. These counts
describe the witnesses, without a lower bound on alphabet
size.

Keeping only the first 16 Caboose columns leaves zero
equations on q after the tables are eliminated. In each
gap the frozen key reproduces zero of the eight reserved
column ties. None of those complete ties follows from
linear span of the calibration equations. The independent
audit checked the table eliminations and literal forward
replay. These are retrospective exposed-data diagnostics,
without an inferred plaintext or a preferred gap.

All 1036 cells loaded. Raw zero-based, header-inclusive
coordinates. Equations, parameter choices, inputs and
code are hash-bound in the result files. The exclusions
concern these fixed separable feedback rules conditional
on the specified equal-input alignments.
