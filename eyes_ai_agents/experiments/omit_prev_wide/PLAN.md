# Test wide arbitrary-deck OMIT_PREV

Use the N1216 rank-tie model with a common arbitrary deck before
raw 1 and a trigger at rank zero. Test all eight N1212 trigger recipes
at strides 1 and 37, deduplicated as before, at widths 63 and 82.
The rank word ties H5 and W1S. Keep the complete W1/E2 bodies and
their tail projections. Other panels serve only as frozen replay
checks when a fit exists.

For every recipe, check the N1216 longest-startup question at the
first closed cut beyond one, 23 for H5 and 19 for W1S. Use the
unchanged compiled local solver and a separate long positive.
If a threshold is impossible, allow one mismatching cell in the
corresponding native window. Otherwise allow the entire window.
Thus no startup length is silently discarded.

Require an arbitrary-shuffle plant at each width to recover a
physical key under the one-cell model before its target batch.
Use fixed seeds, exact H5/W1S words and matched panel lengths.
Give each native query 50 seconds and 200 million nodes, up to
12 concurrent rules, with a 160-second outer cap per group.
Test 82 before 63. A completed width-82 negative may cover the
identical narrower trigger; keep width-dependent recipes separate.
Record capped, infeasible and positive cases. Check positive words
and frozen continuation independently, and preserve full-source
and compilation hashes. All target data is exposed.
