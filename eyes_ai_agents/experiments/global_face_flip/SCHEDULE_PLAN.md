# Complete the finite constant-orientation schedule classification

There are eight rules: ordinary unselected-card global flip g0/1, additional
selected-card flip s0/1, and auxiliary all-card flip A0/1. Selected cards
actually flip g xor s, unselected cards g. Initial run covers all four g1
rules. N618 covers g0s1A0. Before evaluating the remaining g0 rules, freeze
three cases (s,A)=(0,0),(0,1),(1,1), same three starts and all83 auxiliaries.
This includes orientation changes at auxiliary emissions even when ordinary
steps have no global flip. No rank/readout/card-motion changes.

Use a clock that accumulates g per ordinary step and A per auxiliary step;
the same consecutive-card formula difference=(clock_gap+s) mod2 applies.
Two fresh physical fixtures per missing schedule; retain every true pair
and check known forward/backward dynamics in audit. Same impossible-eye
certificate search and raw-relabel control, no optimizer. If any J lacks a
certificate report that rule unresolved. Reference, do not rewrite, N618.
All raw-coordinate/input-hash/prior-exposure conventions unchanged.
