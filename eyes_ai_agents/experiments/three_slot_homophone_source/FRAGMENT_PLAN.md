# Try to settle the one-alias placement using shorter intervals

The whole-panel solver timed out on its matched control. The completed
raw `[6:26)` census proves that any one-alias fit must split the space
character. Test consecutive E5 windows of length 24 and then 32,
starting on a fixed eight-cell grid at raw 3. On each window first allow
no alias, then an arbitrary extra space code if the injective case fails.
If both options fail, that window excludes the full placement at one
alias regardless of entry and attachment chart. Use eight seconds and
16 workers per call, and stop at the first such obstruction. Timeout
means unresolved. A successful local key is replayed physically and says
nothing about whether all windows share a chart or code assignments.

At the first window with a potential obstruction, calibrate on a
same-length E5 word from N1003 with one merged pair of code meanings.
Fix that merged character as the one allowed to split, analogous to
fixing the target's space character. Require a proved fit before
reporting an exclusion from the window. All data are retrospective.

Confirm an exclusion by independently enumerating every space split in
that window with the earlier fixed-word replay solver. Include the case
with no split. Give each fixed partition up to eight seconds on 16 workers.
