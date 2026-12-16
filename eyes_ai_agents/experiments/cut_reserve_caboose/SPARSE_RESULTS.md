# Physical Caboose keys with six reversals and their continuation

For each gap, the exhaustive search checks 53,248 schedules
with at most six counted reversals. Neither gap has a physical
key below six. At six, each gap has exactly one compatible
reversal schedule, the same schedule in both cases:

| Panel | Raw reversal positions |
| --- | --- |
| W1 | 61, 69, 91 |
| E2 | 64, 77, 99 |

The respective compatible decks and reversal classes differ.
Each key replays the continuous 56-eye W1 and 59-eye E2 spans
and all four copies of the 24-slot word. There is no uniqueness
claim for the decks. The frozen keys both extend by one eye
in E2 and zero in W1.

Keeping the six-reversal chronology fixed, every terminal-bit
choice permits a refit through one more eye in each panel.
Through two more eyes, all 16 possible appended update schedules
are infeasible under each gap. These 16 include every possible
update in the two new cells of each span. A separate literal
domain construction and Glucose reproduced the contradictions.
Removing fixed classes leaves them all infeasible. Removing
the 24 head equalities makes them all feasible.

Only offset 13 is needed for the contradiction. After adding
those two cells, W1 raw55 can use slots 7–20, while E2 raw58
can use only 0–5 or 24–34, regardless of the new update bits.
The sets are already disjoint before requiring distinct slots
for different cards or sharing reversal classes. Consequently
the continuous model and either Caboose alignment require more
than six reversals in the original fitted spans to reach
W1 raw[40:98) and E2 raw[45:106). The result concerns this
specific cut-and-reverse model and alignment hypotheses.

The original Z3 cross-check was interrupted because it stalled
on the positive fixed-schedule case. The separate Glucose check
completed, and literal replay verified the physical keys.
Both sparse plants and the adjacent-double negative passed.
The full 1,036-cell corpus was exposed. Raw coordinates are
zero-based and header-inclusive. Input and key hashes accompany
the results. No historical key or plaintext was recovered.
