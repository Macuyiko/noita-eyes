# Price the precise read head that permits a partner move

Use the N504 common-deck prefix-tree relaxation, with
both raw0 framings, arbitrary shared initial order, and
no plaintext ties. For each edge n and head h choose
a nonnegative integer price. Reading at h credits that
price; moving as its partner debits it. The partner
movement of an independently tracked card forces the
same h even if its path was optimized separately. A
physical key costs at most zero, because omitted moves
after last observation only remove debits. A positive
integer matching bound excludes the parameters.

Start with prices16 everywhere. For at most 128 rounds
adjust price by clipped signed excess of partner demand
over read supply for each edge/head. Keep prices at
least one. Use every surviving maximal-K22 offset from
N504 and the example D33 S8 K41. Run exactly the same
method on topology-matched known-key plants. Check that
the unit-head price collapses to N504 timing prices and
audit positive certificates via independent rotating
coordinates and matching. No new plaintext assumptions,
full corpus exposed, no forecast. A nonpositive bound
leaves the physical model unresolved.
