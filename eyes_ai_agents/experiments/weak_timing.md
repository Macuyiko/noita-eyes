# N2186-N2188. Which assumptions force W1 at 60 or 61?

Raw zero-based header-inclusive half-open coordinates from data/corpus.json.
Retrospective compatibility and exclusions. No independent prediction.
N2185 common reset, 83 slots, at most 37 fixed readable slots H including
0. Emit then move. Ordinary h != 0 rotates left one. At 0 use a common
arbitrary permutation P. Unless explicitly relaxed, P[0] and each h-1
for ordinary h are unreadable. W1 and E2 full, 221 reads. The 47
repeat-supported links are column_orbit.fixed. A stronger column i ties
the inputs at W1[i], E2[i+5], W1[i+30], E2[i+40], 32 <= i < 57.

## N2186. Sensitivity

With only the 47, at least two triggers are required. The N2173 late
window follows from W1[59] tied to W1[89], a repeat-supported pair.
The early fork follows from E2[27]=W1[28] and identical 1..24.
Exactly two therefore give 8 early choices times 20 late. Of 160,
24 fail local constraints, 4 more SAT exclusions and 132 replay. With
E2 67 and W1 25 fixed, 17/20 possible late W1 sites replay as well.
Hence neither three triggers nor W1 60/61 follows from the 47.

Keep all 47 plus 24 columns. Ten columns already follow from the 47.
Dropping each other column in turn leaves just 15 two-event choices
after local screening, 9 dropping 32, 6 dropping 55. 13 replay, including
W1 at 62. Requiring three of four inputs equal in that omitted column
gives 52 choices, 37 local exclusions and 15 replay. Only E2 raw 37,
60 or 95 can be the lone unequal input. Each works with W1 triggers
(25,60),(26,60),(26,61),(27,60),(27,61), and E2 always ordinary.
This is one allowed difference in the proposed input alignment, not
an edit to ciphertext. The two-event count is conditional on the guard.

## N2187. Two separate forbidden reads from the same input assumptions

Consider the six W1-only schedules {25,26,27} x {60,61}, E2 ordinary.
Let h be the input at E2[37]. All arithmetic modulo 83. For an ordinary
run a card's next read is at its old head minus elapsed steps.

* E2 card 78 returns at 95 after 58 steps. With the proposed matches
  E2[60] ~ E2[95] and W1[62] ~ E2[37], card 26 at E2[112] needs
  h-58-52 = h-27. Card 73 at W1[88] needs h-26. The latter is ordinary,
  so it sends its card to the former slot, forbidden by the guard.
* With E2[72] ~ E2[37], card 66 at E2[12] is at h+60 = h-23.
  E2[94] returns to card 26 after 34 steps from 60, hence h-92.
  W1[54] ~ E2[94], card 64 repeats at 59 and W1[59] ~ W1[89].
  Card 62 repeats at W1[99], requiring h-92-5-10 = h-24. This is
  exactly the slot forbidden by the ordinary E2[12] read.

Masking E2[112] alone still gives no local survivor across all 160
two-event schedules. With both reads masked and their moves ordinary,
five of the six W1-only schedules fit, excluding (25,61). Separately
refitting each possible symbol at one site with the other masked gives
78 allowed at W1[99] and 77 at E2[112]. All 771 SAT cases physically
replayed. Excluded sets in weak_controls.json. The two conflicts share
the same proposed inputs. They are not independent statistical evidence.

The two required consecutive readable pairs are distinct (offset 3).
Allow exactly these two possible double-producing ordered input pairs,
retain the guard everywhere else, and five schedules fit all 221 reads,
all 25 columns and 47 links with no actual doubles. This proves two
exceptions are sharp for this six-schedule test only.

## N2188. Extension

Test all 15 one-mismatch and 5 two-pair keys as schedule and alignment
hypotheses, refitting all key material, with each N2178 exterior schedule.
Require 421 cells including E1 [0,50), six other [0,25), E1/W1 tied
[29,33) and [37,50). All 60 UNSAT. If W3 first triggers at 6, card 23
starts at 6. E2[88] is also 23 and needs slot 1. Its ordinary move
would send the card to readable 0. Even the two allowed exceptions
cannot end there since E2[112] and W1[99] are ordinary.

Under the strict guard W3 must first trigger before 6 if E2 stays
ordinary. Indeed the E2[88] head is the W3[6] head plus one if W3
has no earlier trigger. Since W3 and E2 share labels at 1,2,5 the
remaining choices are 0,3,4. Test three representative changes per
case. Move only W3 to 0, or move the first trigger of all six panels
outside E1/W1/E2 together to 3 or 4. Preserve later events. All 180
UNSAT. Shared triggers at 3 or 4 leave W3[11]=W2[12] exposed across
still synchronized decks. Other timings, especially additional splits,
remain open. These are not exhaustive nine-panel results.

## Reproduction

Run uv run --no-project --with python-sat python -B experiments/NAME.py
in order weak_time, weak_one, weak_cell, weak_mask, weak_dual, weak_allow,
weak_extend, weak_early, weak_controls. JSON beside scripts except for
the local screen weak_mask (prints surviving schedules). Hashes and keys
in JSON. SAT caps 10000 conflicts, 30000 for dual base and weak_allow.
No timeouts. Pinned prior key in weak_time and 20 synthetic 421-read
pinned checks in weak_controls. No independently checked UNSAT proofs.
