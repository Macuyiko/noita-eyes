# Fixed slot transport rejects the remaining archived R3 schedules

**All 58 distinct full schedules that survived the N1172 trigger-gap screen
fail when the cards must move through one fixed trigger permutation.**
The tested schedules had 89 memberships across the saved result sets. This
excludes those schedules and their recorded landing slots. Other schedules
and keys at the same widths and strides remain open.

| Check | Schedules removed |
|---|---:|
| Relative slot equations cannot fit the reference-frame read domains | 7 |
| Shared-map propagation produces an impossible card transfer | 35 |
| Shared-map propagation contradicts a forced slot or bijection | 12 |
| Every remaining landing slot fails when fixed individually | 4 |

The last four schedules had width 27 and strides 30, 43, 50 and 54. Their
remaining landing sets contained 4, 5, 40 and 4 slots respectively. All 53
individual trials failed. The optional exact search was therefore unnecessary
for this batch.

For each schedule, a read constrains the initial slot of its card in its
frame. The ordinary rotation sets the offset by counting steps since that
frame started. Every trigger connects a parent frame to a new frame, and each
tracked card's new position must be `gamma[(parent_position - offset) % 83]`.
Every connection uses the same gamma. The solver intersects these transport
domains with the relative slot equations and the all-different constraints.
Removing an impossible slot is valid for every completion of the remaining
permutation entries. A retained projection would still need a physical key.

The rejection can be reproduced from an early prefix for many schedules.
Twenty fail by raw 20, 29 by raw 24 and 48 by raw 44. The median reported
boundary is raw 28 and the latest is raw 105. The immediately preceding
prefix stayed open in both implementations for every case. That is a limit
of the verified projection. It does not establish physical admissibility up
to the preceding cell. This gives short branch exclusions to use while
searching earlier trigger choices.

The [independent set-domain audit](audit.json) rebuilt every rejected prefix,
rechecked 329 individual landings as needed, and physically replayed the four
previously exposed full controls. Exhaustive checks covered 103,680 miniature
physical keys. All four controls retained their true keys, but their domains
still allowed numerous root positions and trigger moves, even with the true
trigger schedule and landing supplied. None of these controls demonstrates
key recovery from propagation alone.

The full 1,036 target cells were loaded and historically exposed. Raw zero is
external, and every prefix bound is zero-based and includes the named cell.
The [transport plan](PLAN.md), [landing plan](LANDING_PLAN.md) and
[boundary plan](BOUNDARY_PLAN.md) freeze the scopes. Run `main.py`,
`landing.py`, `boundary.py` and `audit.py` from this directory using
`uv run --no-project python -B`. The JSON receipts retain the schedule
provenance, assignments, hypotheses and input and code hashes.
