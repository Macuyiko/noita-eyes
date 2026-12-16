# Weaving the nine panels into one additive ring stream

With a fixed round-robin panel order, there is no forward-only
reading without adjacent repeated eyes. Allowing each panel to be
read in either direction leaves **12, 3, and 48** routes in the
three header treatments. The smallest additive-ring input support
on those routes is **82, 82, and 81** codes respectively. A
label-renamed control has the same minima.

For each route, take successive columns across the chosen panel
order and skip panels once they run out of cells. Select a direction
for each panel before reading. The three treatments keep all cells,
remove only raw 0, or remove raw [0:3) to set aside the first symbol
and literal common opening. Reverse direction applies to the
remaining cells. The additive rule is a single reversible update
on the woven stream, with input code q(next eye)−q(previous eye)
modulo 83. The first eye is its visible primer. The 443 chart orders
are fixed from N1109. Nonzero increments guarantee no doubles in
the woven stream. No plaintext equalities enter the search.

A necessary graph condition rejects any consecutive panels in the
order when their chosen directions produce the same eye at a shared
column. Enumerate paths using one orientation of each panel, then
check the complete stream, including wrap and ragged-end edges.
Independently count paths by subset dynamic programming and replay
the completed routes in the opposite enumeration direction. All
candidate chart supports on the Eyes and on the relabeled control
are independently recalculated from the distinct observed edges.

| First retained raw index | Eyes routes | Eyes minimum | Control minimum |
|---|---:|---:|---:|
| 0 | 12 | 82 | 82 |
| 1 | 3 | 82 | 82 |
| 3 | 48 | 81 | 81 |

Two fresh 37-code plants use the full nine-panel shape and different
chart orders. Both forbid adjacent repeats within the woven stream
and in each displayed panel. Their header treatment is supplied,
while their weave, panel directions and chart are withheld. Discovery
uses the central complete columns only, with guards at both ends of
each panel in every candidate direction. The generating routes and
charts are recovered from approximately 64.7 million and 31.4 million
descriptions. Each frozen key decodes 325/325 remaining transitions.
The audit checks the selected keys in both directions.

The target uses the sole 1,036-symbol analysis corpus, previously
exposed, with the three omissions accounted for explicitly. Positions
are zero-based and header-inclusive, and ranges are half-open.
Corpus, chart and candidate hashes are recorded. The result rules
out substantially smaller code alphabets for the specified weave
and chart family. There is no evidence here for the near-full
homophonic cases, and other layouts or ring rules remain open.
