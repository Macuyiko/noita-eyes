# One added reversal does not yet recover a common deck

Add one reversal to an untied read inside an original N567
span, preserving every other fitted move. The results are
counts of distinct observable schedules.

| Gap | Tested schedules | Fixed-span rejects | Common-fork infeasible | Common-fork UNKNOWN | Relaxed fits |
| --- | ---: | ---: | ---: | ---: | ---: |
| 11 | 172 | 100 | 48 | 20 | 4 |
| 12 | 116 | 66 | 42 | 4 | 4 |

Every relaxed fit adds a reversal at W1 raw52. The saved
solutions use three W1 bridge reversals and eight E2 bridge
reversals. Their seven shared heads replay independently.
All saved schedules and heads fail injective matching of
card slots, even if the reversal classes are left free.
This last check concerns the saved relaxed solutions, not
every possible bridge for those schedules.

The exact model frees the bridge bits again, restores
distinct cards and fixed classes, and requires the entire
W1 and E2 post-fork passages. All 20 full variants from
the relaxed fits are infeasible with the unmodified word.
All 60 tests using the three earlier singleton repairs
are also infeasible. The capped projection schedules
were not admitted to these follow-ups.

The first execution stopped at the wall-clock blind plant
gate. The unchanged retry passed the blind projection and
literal fixed-span checks. The exact results concern this
one-addition neighborhood and the saved repaired policies.
They do not exclude all nine-reversal chronologies.
All 1,036 cells were exposed. Raw coordinates are zero-based,
header-inclusive and half-open. No plaintext was recovered.
