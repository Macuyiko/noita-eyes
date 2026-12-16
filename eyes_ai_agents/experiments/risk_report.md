# N2189 to N2191. The cost of rare double-producing pairs

All positions raw zero-based header-inclusive half-open. All cells were
previously exposed. Data from data/corpus.json only. Common 83-card deck,
at most 37 readable positions H including 0. Read then rotate left one
except that reading 0 applies a fixed arbitrary slot permutation P.
A possible double pair is (h,h-1) for nonzero readable h with h-1 in H,
or (0,P[0]) if P[0] is readable. None can occur consecutively in the
decoded data because no observed ciphertext double exists.

Fit W1 and E2 full, 221 reads. Impose 47 repeat-supported equalities
and the 25 hypothesized four-way columns of N2185 unless noted.
These are conditional deductions, not a decoded message.

## N2189. Exact minimum numbers of possible double pairs

With zero triggers, N2171 already conflicts with the full columns.
One trigger needs five pairs, two need one and three need none (N2185).
These are separate fits. No extra timing restrictions were assumed.

risk_screen uses segment coordinates. Every equal input fixes a relative
offset between the initial positions of the corresponding cards in
their respective ordinary runs. Reject inconsistent offsets, collisions
and trigger conflicts. Within each connected component, every distinct
ordinary head with a readable predecessor already forces a different
possible double pair. Translation does not change this count. Take the
maximum across components since their heads may coincide. For multiple
events this is only necessary, as different segments can still be linked.

One event: 17/221 placements survive, W1 at 0 or 25..29, E2 at 0 or
25..34. Each has a physical fit. Lower bounds exclude 12 at four pairs.
SAT excludes the other five. Four fit at five pairs (W1 25/26/27/29).
risk_one picks an offset per component, disjoint slots per segment,
and a shared set of readable heads. The trigger card's post-event position
is modeled even when never emitted again. Fill unused slots arbitrarily
and map pre-event to post-event deck to recover P. All keys replayed.
Other panels used only for exposed probes.

Two events: all 24310 placements screened. 23231 fail local consistency,
1041 require at least two pairs, 38 require at least one. With at most
one, 13 SAT, 24 UNSAT and one cap at 30000 conflicts. W1 61 E2 71
subsequently UNSAT at 100000 with opening restrictions disabled. The
13 successful schedules have W1 at 60 and E2 at 63/66/67/68/69/71,
or W1 at 61 and E2 at 63/64/65/67/68/69/70. All 13 separately admit
all seven other opening prefixes through each first trigger, using a
jointly refitted key per schedule. No suffix constraints in this check.

## N2190. Forced plaintext relations and an E1 deadline

For these schedules, W1 and E2 are on the same ordinary rotation
through raw 59. Card 52 at E2[27] and W1[28] forces a possible double
pair. The repeat-supported W1[42] ~ E2[47] aligns 48 and 64 at offset
five. Rewind 14 steps. At 33 card 64 occupies the slot of card 48 at
28, which rotates to its read at E2[29]. Thus E2[33] and E2[29] also
force a possible double pair, in that order. Since only one is allowed,
the inputs satisfy E2[27] ~ E2[33] and W1[28] ~ E2[29]. The forced
pairs refer to separate reads, not to actual plaintext bigrams.

Now assume W1[46] ~ E2[51] from the extra column hypothesis. These labels
are 13 and 63. Rewind 24 steps. If E1 is ordinary before raw 28, card
63 there is one position below W1[22] (card 13). Hence another possible
double pair. Its second head cannot equal W1[28]'s, since 63 and 52
are different cards at the same time and state. Thus E1 must first
trigger by 27. It can only do so at 0 or 25..27 given the common reads
at 1..24. This uses the extra column, not just the weak evidence.

## N2191. Physical tests of the fork

Additionally require E1 [0,50) and E1/W1 inputs tied on [29,33) and
[37,50). Test exactly one E1 event at the four times above. Respectively
13,3,9,8 of 13 schedules fit. Each distinct matching label read after
the event requires P and ordinary rotation to agree on the slot occupied
by that card just before the event, since the following updates match.
The 17 reads use 12 distinct cards. A key with exactly 12 agreements
exists. Also tying E1/W1 [1,25) and requiring a trigger at 0 raises the
bound to 25 distinct cards. All 13 schedules fit, including keys with
exactly 25 agreements.

Keeping the opening and stutter ties, E1 ordinary through raw49 instead:
remove only E2[51] from column 46 while preserving the other three
members and all 47 weak links. All 13 fit with one possible double pair.
Alternatively retain the entire alignment and allow two possible pairs.
All 13 fit again. Both variants admit P with zero ordinary agreements.
The comparisons refit the keys and do not determine the real mechanism.

## Reproduction and limits

Run uv run --no-project --with python-sat python -B experiments/NAME.py
in order risk_one, risk_pair, risk_open, risk_stutter, risk_46, risk_two,
risk_control. Adjacent JSON records keys, hashes, scopes and caps.
Pair and single-event tests use 30000 conflicts, opening fit 50000,
stutter variants 15000. risk_control checks the relative-position screen
on 68 generated cases and prior keys, replays single-event fits and
opening fits. Original two-event keys also used as pinned controls.
No independent UNSAT proof checking. No unique key or plaintext claim.
