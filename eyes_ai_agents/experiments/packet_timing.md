# N2183 to N2185. Testing the dependence on fitted schedules

All coordinates raw zero-based header-inclusive half-open, data/corpus.json.
Exposed retrospective tests. Retain the common reset guarded binary model
of packet_report.md throughout. P takes an old slot to a new slot. Trigger
is the sole head 0, all other heads move cards left one. At most 37 heads.

## N2183. Removing the W2 pin

An arbitrary P can move the W2 trigger within the N2178 first schedule
(421 cells, 47 weak links, 25 columns and E1 stutter). Exactly one event
at 0,9,12,13,14,15,18,19,21 or 23 works. None or the remaining singles
fail. Four first-trigger root collisions, twelve SAT exclusions, no caps.
Thirty thousand conflicts per query. Recovered keys physically replay.

Drop W2 altogether. Retain full W1 (25,60), E2 (67), W3 [0,25) (6),
E4 and W4 [0,25) (7 each) and just 47 weak links. All output cuts free.
N2181 geometry times 83 gives 14642156160 four-packet signed and
19278838944 nonmergeable five-packet forward representations.
Trigger-linked labels leave 3286 and 12589, respectively. All 15377
distinct permutations fail the full label-placement search, maximum 11
nodes, cap 100000. No W2 timing or content used as a fitting condition.

## N2184. A single physical shuffle and a failed extension

Train on W1 and E2 only, with the same three events. Supplement the 47
links with just the columns i=35,43 (W1 i,i+30 and E2 i+5,i+40 equal
inputs per column). These connect the two first trigger labels 54,29
to repeat components. They were deliberately chosen for this property.
No constraints on any other panel. The same geometry leaves 5267685
and 3133566 representations after propagating the trigger-linked labels.
For each remaining component independently try all 83 starting slots of
a representative, propagate equalities and check guard and slot conflicts
against the pinned component. 80 representations, 79 distinct. Joint
root and head search leaves only result index 32, no caps. Its four
circular packets start at old slots 23,33,47,52. Full key and SHA in
packet_core_check.json. Uniqueness concerns P, not the starting deck.

Fix only P and the original training conditions. Refit all initial slots
and heads on each probe. All seven additional panels jointly admit their
first three cells, with ordinary moves forced. Branch on every possible
next trigger choice, including none. Panels with identical prior trigger
positions have identical decks so can select only one triggering label
at a given time. E1 admits [0,25). Each other panel separately fails at
raw 3, symbol 49. W2 raw 3 replacement admits 65/83 labels, excluding 49.
These are shared opening data, not six independent failures. No caps.
All other 25-column hypotheses are optional in this test.

## N2185. Which timings are forced with all 25 columns?

W1 and E2 full, arbitrary P. All 47 links and all 25 columns. Exactly
three triggers total, the minimum from N2175. N2173 requires a W1 event
in [59,69) or [89,99). E2[27]=W1[28] forces different update histories
by 27. The first differing update is at 0,25,26 or 27 because the labels
at 1..24 agree. Thus late_common.candidates(0) covers every possibility.
Of 32960 triples, relative segment-position propagation admits 216.
Each contains an early event as above, W1 60 or 61, and E2 63..71 or
98..109 inclusive. This is a necessary condition under these hypotheses.
In particular, it does not follow from the weak links alone.

Initial SAT budget 10000 conflicts each. Pinned N2178 recovery, then
187 SAT, 13 UNSAT and 16 unknown. Retry unknowns with 80000, then two
different initial phase hints on the last three. Combined 199 replayed
schedules, 15 UNSAT, two unknown (W1 25/60 E2 70 and W1 26/61 E2 71).
No recovered key transfers to a full extra panel without refitting.
No independent UNSAT proof checking.

## Reproduction

Run Python scripts in experiments with python -B from repo root. For
SAT use uv run --no-project --with python-sat python -B. Compile each
C++ file to tmp/NAME.exe with w64devkit g++ -O3 -march=native -static
-fopenmp. Hashes, controls, schedules and original label keys in adjacent
JSON. packet_retime, packet_times, packet_times_check, packet_retry,
packet_diverse in that order. Timing SAT checks include late_verify
positive recovery and direct physical replay.

For NAME packet_free and packet_core run NAME.py --gen, compile NAME
and NAME_controls, run NAME.py. Run packet_free_check.py for the former.
Both compare specialized and generic propagation on 100000 random
permutations, generic planted checks on 48 replayed reshuffles plus 3
prior keys, and specialized checks on positive examples in 83 equivalent
frames. The older four filter survivors also recur in packet_free.

For packet_core run packet_components.py, compile packet_components
with additional -include cstring, run packet_reduce.py and then
packet_core_check.py, packet_probe.py, packet_prefix.py, packet_labels.py.
The 2.72 GB temporary packet_core.json was removed after hash verification.
packet_core_meta.json preserves its metadata and SHA, packet_reduce.json
the surviving permutations. Recreating it can use over 12 GB RAM.
The compact checks from packet_core_check onward work without that file.
