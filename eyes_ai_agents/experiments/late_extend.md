# N2176?2178. Shared openings and the E1 stutter

data/corpus.json only, zero-based raw header-inclusive half-open intervals.
All observations previously exposed. No language or true key identified.
Use the N2175 guarded binary model with a common deck, at most 37 input
positions, ordinary left rotation by one, and one fixed permutation
selected by head 0. Emission precedes movement. Every readable head
must land outside the readable set under its own move. Retain all
47 same-phase weak links and all 25 proposed four-way columns.
No H3 ties on the unfitted E4/W4 suffixes.

## N2176. Extending the openings

Refit the N2175 schedules with free trigger choices on the other seven
panels. At a 50000 conflict budget per search, a global relabeling
(seed 2176) gives a key after inversion covering all raw [0,9).
The other five tests reached caps. At 12 and 25 the free searches
including phase hints all capped (30 runs). Nine generated extra-prefix
checks from the earlier keys passed with known positions and permutation
pinned. Relabelings are solver diversification only.

With the new first events fixed, including W3 at 6 and E3/E4/W4/E5
at 7, and W2 free to take one of four tested schedules, keys cover
[0,12) and [0,15). All four schedules fail [0,25) without another
split. In particular E5[23]=E3[24]=59. If their decks remain
synchronized through update 23, the guard makes 59 unreadable there.
After their shared history through 9, at least one update in [10,24)
must differ. Allow an extra event there, trying 18 placements from
15 onward with W2 triggering at 9. Four SAT, four exclusions and ten
caps. The four keys use 31?36 heads and cover 396 cells (all W1/E2
plus seven openings of 25). The extra event occurs in E3 at 17 or 18
or in E5 at 21 or 23. No frozen key admits a full additional panel.

## N2177. Conditional timing constraints

Add the hypothesis that E1 and W1 have equal inputs in raw [29,33)
and [37,50). Under the W1/E2 schedules used here, E2 stays ordinary
through 50 and W1 triggers at 25 and 60.

If E1 stays ordinary before 42, its deck follows E2's. E1[42]=48
uses the same head as W1[42], hence E2[47]=64 by a weak link.
Let A move an old slot to its new slot after an ordinary read. Label
48 occurs at E2[29] and label 64 at E2[33]. Their read positions x
and y there must satisfy A^13(x)=A^14(y), giving x=A(y), forbidden
by the guard. The 45/50 tie independently gives exponents 16 and 17.
This argument works for any common ordinary permutation.

If E1 starts in sync through raw24, it cannot share W1's trigger at
25 because it emits a different card. Matching stretches forbid triggers
there. First remaining sites before 42 are 26,27,28,33,34,35,36.
For raw0 a trigger at 0 is an additional possibility when the header
is not required to be ordinary.

For a first trigger at t, the card it emits is at head 0 then. In
a panel still ordinary at u, the same card is at A^(u-t)(0).
Two such observed exponents differing by one are impossible because
both heads have to be ordinary and readable.

* W1[25]=E2[48]=29 gives exponent 23. E1[36]=E2[60]=26
  would give 24. Hence 36 fails.
* W2[9]=E2[24]=1 gives 15. E1[27]=E2[43]=40 would give 16.
  Therefore 27 fails if W2 first triggers at 9.

Separate E1 tests require one E1 event, E1 through raw49, all W1/E2,
three N2175 schedules. 21 runs with 50000 conflicts plus 100000 retries
on seven caps and two raw0 header tests. 18 distinct successes, three
exclusions at 36, two unresolved. No assertion that only one E1 event
is possible in general.

## N2178. Combining both fits

Refit the four N2176 schedules, adding exactly one E1 trigger at
26,27,28,33,34 or 35. All raw0. Each solve capped at 50000 conflicts.
Three successes, ten exclusions, eleven caps. Each key fits all 421
cells of the selected regions. Independent inverse-position replay in
late_verify.py checks every tie, trigger, permutation, read and guard.
First unreadable indices under the frozen keys follow.

| Extra events | Width | E1 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| E3 17, E1 34 | 36 | 50 | 25 | 29 | 25 | 25 | 25 | 25 |
| E3 18, E1 33 | 36 | 52 | 25 | 26 | 25 | 25 | 29 | 25 |
| E5 21, E1 34 | 35 | 50 | 26 | 25 | 25 | 25 | 26 | 27 |

Allowing new readable heads greedily up to 37 separately per panel
while retaining the guard only improves W4 in the last row to 27.
An invalid read is failure of that fitted key, not of all possible
refits. All schedules selected retrospectively. Other keys at SAT
schedules and unrestricted event counts remain open.

## Reproduction

Run uv run --no-project --with python-sat python -B experiments/NAME.py
in order late_extend, late_warm, late_fixed, late_split, late_replay,
late_stutter, late_stutter_retry, late_both, late_both_more, late_verify.
Scripts use the N2175 inputs and JSON artifacts. Corresponding JSON
files have hashes and run details. Original-label replay keys are in
late_replay.json and late_verify.json. Seeds and caps are in the jobs.
No independently checked UNSAT proofs.
