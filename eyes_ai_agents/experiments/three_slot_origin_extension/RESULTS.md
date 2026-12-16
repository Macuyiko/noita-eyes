# A longer shared-deck replay with the same opening

One common deck reads 52 body symbols in each of E1, W1 and E2 while
retaining all 24 opening operations from the previous 48-symbol fit.
Everything after that shared opening was free. The fitted interval is
raw [1:53) in each panel, for 156 cells. With the deck and chart frozen,
E1 reads 53, W1 reads 54 and E2 reads 52 before stopping at raw 54, 55
and 53 respectively. This uses the same fixed N1005 chart, with raw 0
outside the model.

## How much of the previous fit can survive?

Retaining 40 or more operations separately in each of the three fitted
words makes reaching body symbol 49 impossible, even if the initial deck
can change. The search traces each card back to an initial slot. Once a
label has been seen, future reads must return to that same origin. With
40 operations fixed, the target search exhausts 254 nodes. The independent
implementation exhausts 239 with different branch ordering and reaches
the same conclusion. Fixing 48 or 44 operations also gives exact
exhaustion. In the matched 48-symbol control, lengths 48 and 44 exhaust,
while length 40 reaches the node cap. Smaller fixed lengths remain open
in both datasets after 160,000 nodes per query.

The direct search was checked against all 120 possible decks on each of
36 tiny fixtures. The known full plant replays all three bodies. Its
purpose is to check the representation of initial slots.

## Freeing the branches

The exact 16-worker CP-SAT model uses the full-body position domains and
cut pair tables from N1202, with equality constraints on the shared
opening only. At depth 52 the plant fits in 4.6 seconds and the Eyes fit in
14.3 seconds. The target enters search at 1.61 seconds. At depth 56 the
control fits in 26.9 seconds when seeded with its 52-symbol deck. The
Eyes search starts at 1.97 seconds and returns UNKNOWN at 55.5 seconds,
with 1,054,056 branches and 204,964 conflicts in the solver summary.
Both searches at 52 passed with the longer shared opening, so the
alternative 12-operation lock was unrun under the planned schedule.

The tested bodies cover 317 of the 1,036 exposed corpus symbols. The
complete lengths inform the position projections and the frozen replay
checks. Positions are zero-based and header-inclusive. Later plaintext
alignment hypotheses, including H1, were left out of these searches.
These are compatibility results under a fixed chart with free operation
words.
