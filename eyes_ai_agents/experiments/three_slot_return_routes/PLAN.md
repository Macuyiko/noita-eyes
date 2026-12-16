# Derive a chart-independent return condition from card routes

Work under the N974 three-slot tree. Between consecutive emissions
of a card, track only non-emitting moves tail(u)→attachment(u) and
attachment(u)→head(u), both labeled by input u. Their undirected
graph is the 83-slot tree. Therefore the card follows the unique
directed route if it exists, with edge labels in input order.

Use this route to check a stronger condition than N994's short
return cut. For any consecutive ciphertext return [a,b], an input
repeat touches a or b and occurs strictly inside the interval at
the other end. This yields an eligible set of consecutive-input arcs.
Any noncrossing subset of ciphertext return intervals gives pairwise
disjoint sets of eligible arcs, hence a lower bound on distinct
input-repeat arcs independent of the chart or starting deck.

Validate physical routing by exhaustive small charts and words.
Run the exact noncrossing interval DP on each complete raw-3 body
and both 30-cell E2 H1 windows, loading all 1,036 exposed cells.
Verify every selected certificate independently and compare the
DP to brute force in tiny interval instances. No solver fit or
plaintext claim; all coordinates raw zero-based and header-inclusive.
