# Naugam's fixed-offset swap and rotation

The exact recipe reads position i, swaps i with i+D, then
rotates by S. For the universal no-double branch, the
largest possible read window is min(delta,83-delta),
where delta=(D+S) mod 83. All 6,889 offset pairs were
considered. The 83 with delta zero have no nonempty
universally no-double window.

| First cell | Head ties | Independent reset survivors | Common reset survivors |
| --- | --- | --- | --- |
| Included | None | 2034 | 1834 |
| Included | Gap 11 or 12 separately | 1856 each | 1622 each |
| External | None | 2034 | 1852 |
| External | Gap 11 | 1856 | 1634 |
| External | Gap 12 | 1856 | 1636 |

The first screen tracks each repeated card from one emission
to the next, allowing motion only through rotation and swaps
where the card is the partner rather than the emitted card.
It propagates necessary relations between read-head choices.
The second screen also demands a common possible initial
position for each symbol across all panels and a one-to-one
matching of symbols to slots. Both allow the individual card
trajectories to choose mutually inconsistent moves. Survivors
therefore supply neither a key nor a full replay. Every
survivor with a common reset needs a window of at least 11
slots, or at least 16 under either Caboose policy, as
maximal windows below those bounds were excluded. The
example (D,S,K)=(33,8,41) survives all six screens.

## Can only the first input differ?

Under a common reset, if all later inputs are shared, each
later output tuple probes the same coordinate immediately
after the first swaps, up to common permutation. At most
one of the distinct first moves touches that coordinate
as a head and at most one as a partner. If three panels
emit different symbols, one of the affected panels must
therefore be reading its own first symbol from the partner
endpoint. E1/W1/E2 raw 25 gives [80,29,69] against first
symbols [50,80,36], with no such own-panel return. The first
split itself contradicts this explanation. W2/W3 also
contradict it at raw 6, where neither output is an initial
symbol of either panel. E4/W4/E5 pass this particular
necessary test at raw 21 but fail it at raw 23. This proof
allows all offsets and window sizes and does not assume
universal no-doubles. It is conditional on the same
starting deck and only the first input being different.

Tiny physical word enumerations verified the repeat and
initial-slot relations. True heads and initial positions
survived for planted inputs. Literal first-move enumerations
verified the opening certificate. Independent set-based
replay checked 54 sampled graph decisions and all offset
reflection invariances. The sole 1036-cell corpus was
loaded and previously exposed. Raw coordinates zero-based,
header-inclusive. Hashes are in the result files.
