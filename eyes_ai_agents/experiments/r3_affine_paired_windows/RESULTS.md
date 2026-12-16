# Fixed affine triggers in the E4/E5 and E1/W1 stutter windows

Under the proposed shared trigger shapes, **56,670 of 142,352
width-27 affine R3 settings fail**. At width 37, only six of
41,492 fail. The window tests use a common but otherwise arbitrary
starting deck in each window. Every tested parameter gets one fixed
affine trigger. There is no timeout, heuristic search or early
normalization of visible labels.

| Exact stage | Width 27 first failures | Width 37 first failures |
|---|---:|---:|
| E4/E5 raw [32:40) | 39,757 | 0 |
| E4/E5 raw [25:44) | 0 | 0 |
| E1/W1 raw [25:40) | 16,913 | 6 |
| Survive all three | 85,682 | 41,486 |
| Also survive the N1092 one-card full-panel filter | 85,324 | 41,404 |

Thus the paired windows eliminate 56,272 width-27 settings
and one width-37 setting that survived N1092's external-header
projection. The long E4/E5 window gives no additional exclusions
over the eight-cell window. The eight-cell test permits zero
through three triggers and subsumes N1161's seven excluded
stride/landing choices for affine permutations.

For a given schedule, the deck at a position maps the current
head to its initial slot by an affine function. The ordinary
move composes it with the stride translation, and each trigger
composes it with the same given affine permutation. If the two
panels emit different labels at a column, a shared trigger is
impossible. Every normal read restricts the emitting label's
initial slot to the transported nonzero heads. A trigger pins
its initial slot to the current head zero. A perfect matching
of those intersections is necessary and sufficient for that
finite window. All compatible schedules are searched until the
first matching, or all choices fail.

The audit independently reconstructs the parameter grid,
replays 146 stratified window decisions using literal deck
orders, and checks all 2,054 body cells of the two arbitrary-deck
plants. The audit also checks each planted true window schedule
and the returned local witness. All 1,036 Eyes symbols were
loaded. Positions are zero-based, header-inclusive and half-open.
All target windows were already exposed.

The exclusions require the shared-shape premise of the relevant
pair, a fixed affine trigger, and structurally forbidden adjacent
doubles. Survivors may use different local starting decks and
schedules in each test. No common key or plaintext is claimed.
