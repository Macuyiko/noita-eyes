# Balanced paths in an additive hidden-state counter

Assume every input adds a fixed increment in a common abelian group,
and the output eye is a fixed possibly many-to-one readout. Equal
plaintext transition words imply a constant relative shift along
each pair of aligned state traces. Use the four N577 windows with
both input entry policies. The entry policy drops the first input
tie but can still use the first emitted eye as the initial aligned
state, since all subsequent increments match.

Remove every eye already proved to need multiple states by N582
and N583. In the remaining labeled map graph, traverse an edge
forward by adding its window's shift and backward by subtracting.
A simple path with zero signed shift count between different
eyes is impossible if all its eyes have only one observed state.
Enumerate all simple paths of up to eight edges, with a hard cap
of 250000 partial paths per policy. A family of vertex-disjoint
paths gives one additional duplicated eye per path. Select a
maximum disjoint family among the retained certificates with
bounded exact search, at most 250000 branches. Report verified
lower bounds even if search caps are hit. This test applies to
all abelian group orders and does not assume numeric eye order.

Keep separate runs with and without the stutter edges. Validate
each selected path against raw windows, matching edge signs
and zero count. A planted 96-element additive control uses
random shifts and a many-to-one readout with 13 duplicate eyes.
A toy noncommuting square verifies the zero-count contradiction.
All data exposed and no plaintext/key fit.

The path certificates also form a finite hitting-set problem.
One duplicated eye must meet every retained path. Use exact
branching on the smallest remaining support, at most 250000
branches, with a greedy cover as the initial upper bound.
Only report the stronger minimum if the search completes.
Replay the cover against all retained supports. It is a
certificate for these constraints, not a counter key.
