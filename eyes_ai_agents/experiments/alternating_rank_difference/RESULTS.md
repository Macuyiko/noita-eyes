# Alternating rank differences with one-eye memory

Two linked charts cannot replace N1107's fitted transition tables
while keeping all eight proposed equal-input passages. The exclusion
holds even with arbitrary bijective charts, arbitrary private phase
offsets, and no alphabet-size limit. It holds when each passage's
first tie is omitted and does not require universal no doubles.

## Model

Let x be the previous eye, y the new eye, and f the current phase
(zero or one). A separable decoder computes input

    A_f(y) - B_f(x) modulo 83.

Each A and B is an independent bijection. Given the input and either
endpoint, the other endpoint is unique. In the linked special case,
the same chart travels with the state through consecutive transitions:

    input = q_(1-f)(y) - r_f q_f(x) modulo 83

for nonzero r_f. Scaling the coefficient on input separately by
phase can be absorbed into the two charts and the r_f multipliers.

The nine panels are taken from the complete 1,036-symbol corpus.
All hypotheses and all data were previously exposed. The equations
use the previous and current eyes at every hypothesized input tie,
with zero-based header-inclusive positions. Every tie lies after raw
1, so the two earlier header/primer choices give the same equations.
The six tied panels have 32 relative phase assignments. Phases in
other panels cannot affect these equations.

## Exact screen

The four independent charts are first screened using linear equation
consequences. All phases are tested under the full and first-trimmed
policies, and with each of the eight maps omitted in turn. On all
eight maps, 26/32 full and 20/32 trimmed assignments force two eyes
to share a rank. The other six and twelve assignments survive the
linear screen. The screen also looked for observed inputs forced to
equal a same-eye transition's input. No additional rejection came
from that check. The surviving assignments are unresolved and do not
establish that injective four-chart keys exist.

For the linked case, E1 and W1 have opposite phases in all survivors.
On a shared transition x to y whose inputs are tied, put
D(y)=q1(y)-q0(y). The equality gives
D(y)=r0 q0(x)-r1 q1(x) regardless of which panel is in which phase.
The common transitions 47→44 and 47→19 force D(44)=D(19).
The common transitions 44→48 and 19→48 then force
(r0-r1)(q0(44)-q0(19))=0. Thus unequal multipliers would force a
rank collision. All four witnesses are inside the trimmed stutter.
For the remaining common multipliers, the exact 82-value scan on each
of the 18 surviving phase cases forces a rank collision in all
1,476 cases.

The independent audit reconstructs the equations from the raw
coordinates, replays all 1,866 linear certificates and checks the
coverage of the phase and common-multiplier scans. Four physical
positive controls with 37 known input codes and the full panel shape
survived their applicable screen. The audit verifies their
permutations, absence of doubles, and all 4,108 decoded transitions
with the known keys. These are compatibility controls, with no blind
recovery or plaintext evaluation claim.

The result rules out the two linked charts only under the given input
ties. It leaves the four independent charts, weaker alignment
hypotheses and arbitrary two-phase transition tables open.
