# N920 card viability on both sides of the cut

Retain N919's exact center-out intervals, cut, expansion order, lexicographic
heads and 100,000-node cap, on both full N913 sources and all target panels.
The only search change is a sound per-card necessary condition. Compute,
for each side, remaining boundary and observed label, which positions can
follow the remaining binary trace of when that label is emitted. At each
step try all possible legal heads for the single tracked card. This is
the one-card relaxation behind N884, applied to both sides of one
interior deck. At each branch, all bound labels must pass on the side
advanced. A freshly bound label must pass on the other side as well.
Unbound labels and interactions between tracked cards are relaxed.

Record per-case nodes, candidate/prune counts, runtime and all results.
Same 180-second between-interval guard per dataset. Compare each outcome
against the exact frozen center-out baseline and separately count additions
beyond its three-arm union. Practical gain means a whole-body witness or
at least one additional selected 32-cell target witness beyond that union.
This is retrospective and capped, with no model or source changes.

Check the one-card tables against an independent physical-frame oracle for
each processed interval. Check all 276 n5 patterns of lengths 2–6 at
every cut, with direct legal-input enumeration. The two full planted
sources must retain every true trajectory and every previously found
interval must remain reachable within the same node cap. Independently
verify every physical witness. Falsify on any loss or replay disagreement.
Only independently certified exhaustion may exclude a model. Timestamps
of controls and target are already exposed. Load all 1,036 target cells,
record hashes, and keep raw zero-based/header-inclusive/half-open indices.
