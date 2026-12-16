# Exact first trigger candidates for the common R3 reset

**At least one panel must trigger by raw position 7** under the
common reset and the tested structural no-double rotations at widths
27 or 37. N1154 had bounded it by raw 8 from the all-normal horizon.
Raw 8 also fails when exactly one of its emitted labels is assigned
the trigger slot. Before the first trigger the trigger permutation
is irrelevant, so it is left arbitrary here.

| Raw position | Labels that could occupy the first trigger slot, either width |
|---:|---|
| 1 | 66 |
| 2 | 5 |
| 3 | 48, 49 |
| 4 | 62, 75 |
| 5 | 13, 54 |
| 6 | 2, 23, 69, 75 |
| 7 | 29, 46, 60, 74 |

If the first trigger occurred at position 1 or 2, all nine panels
would trigger together. At positions 3–5 it would involve exactly
three or six of the nine panels. At position 6 or 7 some candidates
trigger in just one. These are possible prefixes, with no validation
of their later schedules. The proposed early E1/W1 and E4/E5 shape
ties remove none of the surviving first-trigger candidates.

The test tried 580 stride/position/label combinations at width 27
and 220 at width 37. It found 443 and 171 partial matchings
respectively. Before the candidate time, require each observed
label to occupy an ordinary origin slot in every panel. At the
candidate time exactly one label occupies the trigger origin slot,
while all others remain ordinary. A matching is sufficient for
this finite prefix, and every discarded case has a Hall-deficient
set from its label domains.

The audit independently verified all 800 target certificates by
physically rotating the origin slots. It checked 120,960 small
deck trials and retained both arbitrary-deck planted first events.
All 1,036 Eyes cells were loaded and previously exposed. Coordinates
are zero-based, header-inclusive and half-open. Input and result
hashes are retained. The position and label are still unidentified
on the actual Eyes.
