# Extend the shared three-panel fit by tracking initial slots

Fix the N1005 chart and one arbitrary deck before raw 1. Use the complete
E1, W1 and E2 bodies. Freeze each panel's operation prefix from its N1202
48-cell witness at one of lengths 48, 44, 40, 36, 32, 28, 24. Everything
after that cutoff is free. The initial deck is free except for bindings
forced by the selected prefix. At a read, an already bound label forces
one slot and thus at most one operation. A new label can use any unbound
initial slot currently at a read position. Jointly branch over the three
panels' continuations using fewest available choices first.

Run the same schedule on the matching N1202 48-cell plant fit and the
target. Start at each cutoff with the first horizon in 49, 52, 56, 64, 80,
full that exceeds the dataset's best physically verified replay. Use at
most 160,000 search nodes and 12 wall-clock seconds per query. Move to the
next cutoff after a cap or exhaustion. A fully explored negative result
only eliminates continuation with the named fixed prefixes. Full-body
replay of a completion measures extension over already exposed data.

Check all 120 decks for each small fixture against physical simulation.
Include a physically planted full continuation and negative cases.
Independently re-encode every saved key and measure its first unreadable
cell in each full panel. Optional H1 follow-up requires a full replay first.
