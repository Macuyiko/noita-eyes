# Full-corpus repeat constraints for a wheel with two allowed steps

Keep the N1076 additive wheel with an arbitrary injective symbol
chart and a contiguous read window of width K. Restrict the wheel
to two distinct steps a and b. The rule selecting a step may use
any state, input or history. Require both steps to universally
prevent adjacent repeats, which is equivalent to
K <= a < b <= 83-K. Neither plaintext equality nor a shared
starting state is needed for the full-corpus test.

## Exact full-corpus filter

If the same symbol occurs L steps apart, its two chart coordinates
agree. The wheel's net displacement must therefore be cancelled
by the difference of two input slots in [0,K). Using j of the
larger steps yields L*a+j*(b-a) mod 83, with 0 <= j <= L. At least
one of those residues must have circular distance from zero at
most K-1. Each observed repeat gap thus gives a lower bound on K.

Enumerate all 3,321 distinct unordered nonzero step pairs. The
ordinary framing has 111 distinct same-symbol lags and the
external framing has 110. Both give the same outcome:

- 2,042 step pairs fail at every legal width.
- 1,279 pairs retain a nonempty width range under this necessary
  filter. At width 23 exactly 501 pairs remain.
- The smallest gap between the two steps at width 23 is 4,
  attained by (35,39) and its reflection (44,48). At any width,
  the only remaining consecutive step pairs require K at least 33.
- Steps 41 and 42 allow only width 41. A three-step repeat
  already rules them out at every smaller width.

The receipt stores one observed coordinate witness per lag and
the exact surviving width ranges. The independent audit
recomputes every reachable displacement by cyclic bitset
iteration rather than multiplying the number of larger steps.
This checks every tested pair and both frames. Compatibility
here checks each necessary repeat constraint separately.

## Five-copy geometric and physical tests

Separately adopt N1078's hypothesis of a shared word across all
five aligned copies. Use only three hidden states, with
input-selected bijections and step choice independent of wheel
anchor. The earlier analysis provides ten candidate partitions
of the copies. Divide the chart coordinates by the nonzero
difference b-a. Then the change of relative offsets between
two copies must be the difference of two bits, with one bit
per hidden class at each tick. Fit this normalized constraint
without requiring a physical width or a particular step pair.
Six partitions have explicit chart and relative-step witnesses.
The four other cases returned INFEASIBLE in native CP-SAT;
they have no independent solver certificates here.

A width-23 physical local test of (41,42) recovered a generated
positive case and found no target witness. The exact lag filter
supersedes that target probe. With the six witnessed partitions,
24 further target probes tested four width-23 step pairs retained
by the lag filter. Twenty returned native INFEASIBLE and four
UNKNOWN. No physical target witness was obtained. The solver
outcomes are diagnostic and supply no additional certified
exclusions.

The finite solver budget was five seconds per normalized
partition, ten per case for the first fixed pair and plant,
and four per case for the other pairs, all with 16 workers.
The audit independently checks all six normalized witnesses and
the full 108-cell physical plant. No target input letters,
key or plaintext are established. The whole input corpus
was previously exposed. Only the explicit local test subsets
the observations. Coordinates are zero-based, header-inclusive
and half-open. Exact input and source hashes are pinned.
