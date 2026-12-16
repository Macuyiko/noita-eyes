# First two separators for the consecutive-alias rotation model

The first two separators jointly rule out 6,827 of 9,248
combinations of reset framing, rotation pair, and first-boundary
history. Every rotation pair still supports some first histories
in the two-boundary relaxation. The shortening is conditional on
the N1219 consecutive-alias and short-rotation model.

| Reset framing | N1218 first histories | Ruled-out rule/history pairs | Supported rule/history pairs | Histories supported by at least one pair |
| --- | ---: | ---: | ---: | ---: |
| Raw 0 | 382 | 4,509 | 1,603 | 355 |
| Raw 1 | 196 | 2,318 | 818 | 181 |

In the most selective case, `(-1,-1)`, 16 raw-0 and 11 raw-1
histories survive. The largest surviving shortest first word
still has length 7 in raw 0 and 6 in raw 1. There were no
caps or skipped histories in the two-boundary census.

For each first history, the engine binds every observed initial
separator label to its phase slot. It excludes all earlier
ordinary labels from those four slots. Candidate second
separators are then checked on one shared shifted deck, so a
label at a reused position has to agree across panels and
rotations. The ending deck is obtained by matching with one
allowed N1218 initial quartet and applying its slot domains.
The test preserves the necessary ordinary residue condition
within each shift. Actual ordinary-pool grouping across shifts
and all cells after each second separator remain outside this
test. A panel with no second separator contributes its entire
tail. All 1,036 original cells were previously exposed,
including the nine raw-0 cells omitted in the raw-1 framing.
There are no plaintext alignment or language hypotheses.

The search agreed with a full six-card oracle on 238 first
histories covering 80 fixtures. Two full-size shuffled-deck
plants retained their generating first histories after the
physical two-boundary check. The audit independently replayed
all 2,421 target witnesses through their second boundaries,
checked their initial quartets and repeated four target cases
under bijective relabeling. Saved indices are zero-based
within each framing. Add the framing offset for header-inclusive
raw coordinates. The result and audit JSON files hold corpus and
input-table hashes, complete statuses and witness decks.

## Full-panel rerun

The two-boundary filter let the unchanged N1219 search exhaust
one previously capped case, raw 0 with `(-1,+1)`. This case
entered the rerun with 54 of 382 first histories and exhausted
after 30,962 nodes. The other 24 reruns remained unresolved.
Across the two studies, eight full-panel cases are now excluded,
24 are unresolved and no compatible full-panel deck was found.
The filtered solver still returns compatible schedules for both
full-size plants. They calibrate the relaxation, which can
admit schedules beyond the physical generating schedule.

Run from the repository root with
`uv run --no-project --with numba==0.68.1 python -B experiments/r1_second_rotations/run_projection.py`.
The full-panel rerun command is
`uv run --no-project python -B experiments/r1_second_rotations/recheck.py`.
The audit command is
`uv run --no-project python -B experiments/r1_second_rotations/audit_projection.py --full`.
