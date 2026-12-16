# Deck repairs extend the raw-33 fit to 54 symbols across three panels

The raw-33 one-difference variant now has one deck reading **55, 63,
and 54 body symbols** in E1, W1 and E2. It retains the fixed N1005
chart, the 24-operation N1203 opening and equal E1/W1 operations
throughout raw [29:50) except at raw 33. The previous deck for this
variant read 53, 59 and 52.

| Sole differing raw position | N1207 frozen lengths | After each local search |
|---|---|---|
| 33 | 53, 59, 52 | 53, 60, 54 → 55, 60, 54 → 55, 63, 54 |
| 36 | 53, 52, 52 | 58, 52, 52 → 58, 53, 52 → 58, 53, 52 |

Each search tries every one- or two-transposition change among the
63 slots whose labels are unread in the frozen opening. These slots
are tracked in the deck immediately before raw 25. This uses the same
neighborhood as changing the corresponding initial slots. Each round
checks 2,027,214 swap sequences, skipping one ordering of disjoint
swaps. Some overlapping-swap sequences reach the same deck. The score
first maximizes the minimum replay length across the three panels,
then the total length. The third raw-36 round exhausts that neighborhood
without a score improvement. The third raw-33 round improves the score
and reaches the planned round limit.

Two controls with matched lengths, branches, one-break constraints and
the E1/W1 equality mask were damaged by two disjoint swaps on labels
unread through 52 body symbols. The method recovers the original 83-card
deck in one neighborhood for each control. These controls test recovery
when the generating deck is already within two swaps. They do not
estimate recovery from unrelated decks. The independent audit checks
the deck identities, exact swaps, candidate counts and physical replay.

All 1,036 target cells were exposed. The search uses the three complete
bodies and stops a replay at the first unreadable symbol in each.
All raw coordinates are zero-based and header-inclusive. The experiment
preserves a model-conditional equality policy throughout and supplies
no plaintext interpretation.

## Exact 56-symbol searches

Each exact search uses the repaired deck or a corresponding control
hint that stops below 56. It keeps the same opening and one specified
difference, with no full-body projections. Both matched controls pass.

| Sole differing raw position | Control | Eyes | Eyes search start |
|---|---:|---:|---:|
| 33 | Fits in 3.52 s | UNKNOWN at 65.46 s | 1.29 s |
| 36 | Fits in 7.75 s | UNKNOWN at 66.13 s | 1.45 s |

All exact searches used 16 workers. The settings at 60 and 64 remained
unrun. Both one-break cases remain open at 56 symbols.
