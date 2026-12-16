# Rare labels as clock-reset delimiters

Reserving 0, 27, or both as clock-reset codes does not
get the tested shared-cycle model below 53 total codes.
All 12 variants fail at 52. This covers both reset
framings and both linear and circular phase counting.
The no-marker clock already has the same proven lower
bound. The experiment gives no positive reason to treat
either rare label as a delimiter.

| Reserved labels | Raw-0 linear replay | Raw-1 linear replay | Linear cap 52 | Circular cap 52 |
| --- | ---: | ---: | --- | --- |
| 0 | 62 codes | 61 codes | Excluded in both frames | Excluded in both frames |
| 27 | 62 codes | 61 codes | Excluded in both frames | Excluded in both frames |
| 0 and 27 | 63 codes | 62 codes | Excluded in both frames | Excluded in both frames |

The full fitted replays in the table give upper bounds
only. They were produced by a greedy search and are not
proof that the exact minima increased. No circular
upper-bound search was made. For comparison, the no-reset
fits used 61 and 60 codes.

Each marker outputs its own reserved label and restarts
the cycle. All ordinary labels keep one shared initial
order, so the clock has 82 positions for a single marker
or 81 for two. The reserved codes count toward the total
alphabet. In the linear variant, the stored first cell
starts at phase zero. In the circular variant, a panel
with a marker continues around the stored cut from the
last marker in that panel. A panel without any marker
starts at zero. These are specified reset rules, with
no fitted per-panel phase.

An independent array enumeration reproduces the five
densest patterns' minima of 41 to 43 ordinary heads,
depending on the construction. The exact solver tested
all six linear cases at 41, 46, 50 and 52 total codes,
and all six circular cases at 52. There were no caps.
All nine panels and all 1,036 original cells were loaded
with explicit raw-0 and raw-1 views. All target symbols
were previously inspected. No plaintext matches or
language were supplied.

Eighty tiny oracle tests and three full-size physical
controls passed. The audit reconstructs each reset phase
directly from the positions of the preceding markers.
It checks the serialized query hashes and independently
replays the six fitted charts and all controls. The
registered cuts are zero-based and header-inclusive.
Other interpretations of either label remain open.

```text
uv run --no-project python -B experiments/marker_clock_reset/run.py
uv run --no-project python -B experiments/marker_clock_reset/compare.py
uv run --no-project python -B experiments/marker_clock_reset/circular.py
uv run --no-project --with numpy==2.4.3 python -B experiments/marker_clock_reset/audit.py
```
