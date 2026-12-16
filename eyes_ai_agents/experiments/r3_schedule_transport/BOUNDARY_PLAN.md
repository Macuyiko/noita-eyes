# Locate early rejection of the frozen schedules

Keep every archived candidate's parameters, exact schedule and landing
mask. For each, find a short prefix that the same verified propagation
excludes. Binary-search the raw boundary, truncating all nine panels at
the same raw coordinate and retaining flags only for observed cells.
At each cut first run the landing-mask check, then test each remaining
slot separately. A retained or capped projection is only an unresolved
prefix. Verify the reported cut and the immediately preceding search
result independently. Run the true physical schedules as positives.

Use the existing 30-pass and 25-second caps per propagation call, up to
six processes, and a 90-second per-schedule localization cap. A previously
verified full rejection stands even if localization caps. The raw cut is
an upper bound on where the specified schedule becomes impossible, not
a statement about different trigger schedules at its parameters.
