# N386. Slot transport for the four-read switch cases

Use the N385 minimum covers and the full N384 equality policy, unchanged.
Test exactly four differing read choices in E4[51:98)~E5[52:99).
The two physical slots A and B are fixed. Each differing aligned read has one
output at A and the other at B. Enumerate all eight orientations per cover
after fixing the first orientation by symmetry. All 43 remaining aligned
reads use the same slot across decks. Reads outside this run are left free.

Use distinct-card state slots and transport known equal-slot pairs in both
directions over each pair of updates tied by the legacy policy. A collision
within one deck state or between A and B rejects the orientation. Allow
arbitrary initial decks and a free gate. Other conditions of an actual key,
including updates shared by any newly identified input symbols, are relaxed.
An uncontradicted orientation is only a necessary-condition result.

Budget 32 orientations, 128 transport sweeps each. Retain union explanations
and verify collisions independently. Check a reversible planted two-slot
switch and a conflicting slot assignment, then compare a global card-label
renaming for invariance. All 1036 raw cells are loaded, raw zero is external
by hypothesis, and all data are exposed. No fit, prediction or statistical
comparison. Raw coordinates are zero-based and half-open.
