# Extend the repaired decks with exact search

Reuse the N1207 physical solver, with the N1005 chart, frozen
24-operation opening and exactly one disagreement in the chosen
position of raw [29:50). No full-body projections or H1 ties.
Use the best local target deck as a hint for each site. For each
control, shuffle only labels unread in its three 52-cell prefixes
and take the first fixed-seed hint stopping before 56 in at least
one body. Neither that hint nor either target hint reaches 56.

At each site try a common depth of 56, then 60 and 64 on successive
paired success. Give 16 workers and caps of 65, 90 and 110 seconds
per solve, with a six-minute combined soft budget checked between
solves. Use the previous fitted deck as a hint after a success.
Try the target only if its matched control solves at that depth.
Verify exact replay and frozen continuations independently. All
Eyes data is exposed. An infeasible verdict pertains only to that
site, chart, opening and depth. UNKNOWN gives no exclusion.
