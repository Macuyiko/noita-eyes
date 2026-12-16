# Minimum bank cover after the two-bank exclusion

A bank's chronology can be checked in isolation. Enumerate
every nonempty subset of tied card classes present in W1
and every assignment of the E2-only classes to that bank.
For each candidate impose all within- and cross-panel head
ties before symbolic replay. A partition of all classes
into valid banks is an exact-cover instance. Minimize bank
count, retaining enough distinct card slots for each bank.
Run both gaps. Also report a W1-only minimum with its own
classes, without the cross-panel bank equalities.
Budget 2^23 candidate bank masks per joint gap and 2^19
for W1-only. Independently verify the two-bank exclusion
using single-bank candidate masks and replay any cover.
This follows the completed binary test and uses the same
previously exposed contiguous spans.
