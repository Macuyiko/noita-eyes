# Sharing read slots and passive moves in the mirror-swap model

Keep the N1102 rule. Read and emit slot i, swap it with
A-i, then rotate right by S on the 83-slot deck. Use
a shared unknown starting deck, a contiguous window and
the structural no-double condition. There are no guessed
equal inputs, language assumptions or inferred key slots.
The sole target is the full 1,036-cell corpus. The external
header run uses all 1,027 body symbols.

## One read slot for all cards

Identical literal prefixes imply identical deck states
under a deterministic shared reset, so represent all
panels by a shared prefix tree. At each node, keep
possible positions for each card. At each transition,
test each possible read slot against the before and
after domains of every card. A slot survives only if
each card has a position consistent with that same
swap and rotation. Keep only supported positions.
Apply the necessary distinct-slot conditions, Hall
constraints at prefix forks, and a perfect matching
at the shared root. Alternate backward and forward
passes, stopping at a fixed point or after 12 passes.

| Framing and width | Entering tree check | Survive all-card check | Survive passive timing check |
|---|---:|---:|---:|
| Ordinary, each maximum | 2,506 | 2,099 | 2,096 |
| External, each maximum | 2,537 | 1,857 | 1,857 |
| Ordinary, 37 | 768 | 768 | 768 |
| External, 37 | 768 | 750 | 750 |

The external framing puts the common body opening in
a shared deck state. In the ordinary framing the
different first symbols take different branches
before the body. The difference in scope explains why
body-state sharing is relevant to the external check.
Neither pass claims that its retained domains form a
full key.

## Several cards can demand the same passive move

For every interval between consecutive emissions of a
card, compute its minimum number of passive swaps and
all ticks at which a passive swap lies on any
feasible projected path. Use the supported head and
card domains from the tree check. A path can choose
from those domains freely, which relaxes the joint
history, so its exact minimum is a lower bound on
the physical requirement.

In a real trace only one other card can be swapped at
a tick. Intervals between successive emissions of the
same card do not overlap in their internal ticks.
Therefore all the minimum requirements in a panel must
be schedulable on distinct eligible ticks. This
necessary matching test adds three exclusions. All
three concern E3 at maximum width 27.

| A | S | Passive moves required by the cut | Eligible ticks |
|---:|---:|---:|---:|
| 71 | 66 | 3 | 2 |
| 60 | 76 | 4 | 3 |
| 61 | 76 | 4 | 3 |

The literal audit enumerates physical heads and verifies
the shared-domain rejections at width 37, sampled
rejections and survivors at maximum widths, and all
six full plant keys. It separately reconstructs all
three overloaded interval sets and their eligible
times without the optimized gap recurrence.

The budget was every N1102 survivor in both framings
at its maximum width or at width 37, with six physical
controls. The result and audit pin the corpus, native
implementations and exact cut evidence. Positions are
zero-based, header-inclusive and half-open. The named
gap endpoints are consecutive emissions and only ticks
strictly between them count toward its passive demand.
All data were previously exposed. Unresolved settings
provide no key or plaintext.
