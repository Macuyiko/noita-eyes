# N446. Exact transposition distances of the boundary maps

Overlay the two partial bijections as colored matchings.
Existing alternating cycles must stay intact. Each path
with equally many source and target vertices can close
independently. Each source-heavy path must share a completed
cycle with a target-heavy path. Pairing these paths attains
the maximum number of cycles. The minimum transposition
distance is the deck size minus that maximum.

The exact pairwise minima are 2 for E4/E5, 4 for E4/W4
and 10 for W4/E5. Literal completions attain all three.
The W4/E5 minimum concerns the product of the intervening
updates. It does not improve the six-extra-slot bound or
show that any completion factors into the required swaps.
Tiny exhaustive oracles check the formula and the
independent checker replays all three raw maps and completions.
Full 1036 exposed cells loaded, raw zero external.
