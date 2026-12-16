# N2256. Conditional randomization of the N2255 stutters

All four raw prefixes previously exposed, zero-based header-inclusive
[1,50) E1/W1 and [1,43) E4/E5. Common reset at 1. No prediction split.
The question is whether one key with at most 37 inputs can give at most
four aligned substitutions in E1/W1 AND at most eight in E4/E5. One key
per four-prefix instance. Keys can differ across instances.

## Sampling and budget

500 independent seeded draws per scheme. Keep the actual histories to 25
and 21 respectively and every cell outside the two stutters. Shuffle
mismatch symbols independently within each panel. In scheme 1 leave
equal outputs untouched. In scheme 2 also shuffle equal columns jointly
within each pair. Reject if any equality changes or a double occurs,
including across either boundary. Each panel keeps its exact histogram.
Each scheme had 500 distinct four-prefix instances. These are conditional
comparisons using the same data, not independent evidence for a cipher.
Neither preserves every long-range repetition, isomorph or class property.

For real and controls, compute N2255 phase lower bounds for orders 2,41,82.
Attempt up to 256 greedy shared placements, identical RNG seed per instance.
The first 32 favor (17,19), already known to fit the target, then draw from
all 85 representatives. The fit heuristic uses shortest paths returning to
zero difference with fewest silent edits among paths to each state. Search
failures do not exclude. N2255 synthetic checks repeated for 85 keys.
Every fit encrypts all 182 reads and independently decrypts via inverse
card locations. Exact keys, seeds, input hashes in hold2_null.jsonl and
hold2_null.json. Reproduce with hold2_null.py then hold2_null_audit.py.

## Additional necessary test

The audit carries a shared graph of token position differences across
both pairs. Each unedited read forces its position difference to be
the phase difference. Units are the difference of the two shifts, modulo
its order. Reject inconsistent cycles or two different tokens with equal
coordinates. Permit all three relative increments on edits, except that
equal tokens at equal phase cannot be edited. Allow any final phase, any
edits up to the two ceilings and ignore the alphabet cap. Failure for all
three orders excludes the instance. Success alone proves nothing. This
test also passes the order used by each replayed key. Audit hashes and
statuses in hold2_null_audit.json in original JSONL order.

## Results

The real case replays at (4,8) on attempt four. The two tables below
use successful witnesses, not claimed exact minima for the controls.

| Scheme | Fit | Excluded | Unknown | Possible fit rate in sample |
|---|---:|---:|---:|---:|
| Fixed equal cells | 358 | 120 | 22 | 71.6-76.0% |
| Shuffled equal cells | 178 | 259 | 63 | 35.6-48.2% |

| Scheme | (4,8) | (4,7) | (4,6) | Fits using (17,19) |
|---|---:|---:|---:|---:|
| Fixed equal cells | 356 | 2 | 0 | 356 |
| Shuffled equal cells | 36 | 132 | 10 | 177 |

The bounds assign all unresolved cases first to failures then to successes.
They are not confidence intervals. The edit ceilings are common under both
schemes. No inference about full-corpus compatibility or actual plaintext.
