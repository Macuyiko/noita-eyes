# N2192 to N2195. Opening splits with one possible double pair

Raw zero-based header-inclusive half-open, data/corpus.json only.
Every cell exposed previously. The 13 schedules were selected on W1/E2
only, using N2189 (full W1 E2, 47 links and all 25 columns). The same
assumptions apply throughout. One common 83-slot root, at most 37 fixed
read positions including 0. Read then rotate left one except at 0,
where one arbitrary permutation applies. At most one ordered input
pair could cause an adjacent double. Count trigger reads per panel,
including when synchronized panels take identical steps.

## N2192. Two deadlines and retrospective forbidden symbols

Write x for the input at E2[27]. The sole possible double pair is
x followed by x-1. From N2190, E2[33] uses x and W1[28] uses x-1.
All arithmetic is modulo 83.

If E4 is ordinary through 7, its card 29 at 8 is one step below W1's
card 29 at 7. Hence W1[7] uses x. W1[25] returns to card 29 and uses
x-18. E2[50] returns to card 64 from E2[33] and uses x-17. This makes
another possible double pair since E2[50] is ordinary. Contradiction.
This proof only uses the repeat-supported W1[42] ~ E2[47] among the
alignment links in N2190, given the late W1/E2 trigger times. Identical
reasoning applies separately to E3, W4 and E5. They share the symptom.

If W3 and W2 are ordinary through 11, W3[11] and W2[12] read 26, so
W3[11] uses x. W1[51] returns to that card at x-40. W1[54] returns
to card 64 from E2[33] at x-21. The extra match W1[54] ~ E2[94]
gives E2[112] at x-39 via card 26. This is a second possible double
pair. Thus W2 or W3 must first trigger by 11. The extra match in this
argument is a hypothesis. Neither argument assumes an ordinary final
probe read.

risk_deadline masks the final read in each test and refits everything
except the W1/E2 schedule, allowing either update on the probe. Union
across the 13 schedules admits all E4[8] except 29. For W2[12] with
both W2 and W3 [0,12) ordinary, all except 20,26,60,70. One schedule
failed the latter pre-probe fit. All probe witnesses physically replay.
This is a failed continuation of ordinary rotation, not evidence that
the true mechanism predicted a symbol.

## N2193. Five is sharp for 396 reads

Fit W1 and E2 plus [0,25) on the seven remaining panels. The two
deadlines require at least five more events. With five, W2 must take
one because an ordinary W2 [0,16) fails on each schedule (risk_cut2).
Thus W3 stays ordinary. W2 must split at 0 or 6..11, since 1..5 are
the same as W3. Of 91 W2/W3 cases, 65 pass. E3/E4/W4/E5 must each
trigger at 0,6 or 7 for the same reason. At most one distinct header
can trigger, all others have the same history through 5 and identical
cards at 6 and 7. So all non-header cases in this group trigger together.
Of 546 combinations after W2/W3 screening, 49 fit. Independent replay
and coverage check in risk_audit. No caps for the enumeration.

## N2194. Transfer at raw 25

None of the 49 example keys reads all seven raw25 symbols frozen.
With root, moves and heads refitted, 27 schedules fit jointly. Seven
random controls preserve the exact equality partition and avoid every
previous label among the seven. The real tuple has this property too.
Counts at identical 8000-conflict budgets are 41,43,48,38,46,18,43.
One common shuffled order with incremental solver reuse, no caps.
These are local flexibility controls only. All outcomes were decided.

## N2195. Adding the stutter requires at least seven outside W1/E2

Extend E1 through raw 49, tying inputs to W1 at [29,33) and [37,50).
N2190 requires an E1 trigger at 0 or 25..27. Thus six additional events
would mean exactly one E1 trigger and the five in N2193. For nonzero E1
timing, the 49 fits and N2191 single-event screen leave 90 schedules.
For E1 at 0, revisit all 65 W2/W3 survivors as E1[0] may now be a trigger.
Exclude W2 also triggering at 0. The remaining 52 times two shared group
timings give 104 schedules. Of 194 total, 39 root collisions and 155
SAT exclusions. No caps. 33 synthetic 421-read pinned controls replay.
The optional raw25 transfer test risk_six was superseded by risk_six_fit.
Selected seven-event attempts with one extra change in E1, W3 or E3
failed (96,200,125 attempted, including local rejections). These pilots
are not exhaustive. Attainability of seven remains unknown.

## Search limits and reproduction

Before targeted enumeration, risk_lazy tried free histories, growing SAT
constraints along encountered card paths. For 421 reads without E1 ties
all 13 schedules capped (30000 conflicts or 600 new path/card entries,
checked between solves). Three synthetic pinned controls passed. With
randomized initial phases and hidden key, risk_blind found none of three
long generated continuations within budget but all three shorter [0,13)
cases. It found 12/13 real short fits, one capped. Success means a
compatible key, not necessarily the planted key. No exclusion from caps.

Run uv run --no-project --with python-sat python -B experiments/NAME.py.
Names in order risk_lazy, risk_blind, risk_minfork, risk_cut, risk_cut25,
risk_cut2, risk_deadline, risk_split, risk_five, risk_zero, risk_next,
risk_six, risk_six_fit, risk_six_zero, risk_seven, risk_seven_w3,
risk_seven_e3, risk_audit. Adjacent JSON records scopes, hashes and
solutions. Main opening fits 10000 conflicts each, six-event fits
20000 each. SAT negatives do not have independently checked proofs.
