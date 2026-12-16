# N2179 and N2180. Can the two misses be repaired?

Retrospective compatibility only. Same model, equality assumptions and three
trigger schedules as N2178 in late_extend.md, in late_verify.json order.
Raw header-inclusive zero-based. W1 and E2 full, E1 [0,50), six others
[0,25). Fit 421 reads. Special head 0 can occur freely on the next read.
No suffix H3 or language assumptions. Separate from N2067 paperclip.

## N2179

Require W3[25] and E4[25] to be the same symbol. Refit the special
permutation and up to 37 guarded heads. Fixed starting decks allow
24,24,20 symbols respectively, never 18. Even swapping just 18 with
any card fails for 18 (identity included, 45/44/37 local failures,
38/39/46 SAT exclusions). On schedule three freeing the 29 cards
unseen up to and including the first triggers suffices to admit 18.

Free all root positions except those forced at first triggers.
Schedules one and two each admit all except 1,11,44. Schedule three
admits 76 with 1,11,59 impossible and 4,7,51,79 capped. Across them
81/83 work. This is maximal since 1 and 11 are the preceding symbols.
The other exclusions follow directly too. E4 shares a deck at raw 24
with E5 in schedules one and two, with E3 in three. Their respective
outputs 44 or 59 move outside the readable set on the same ordinary
step. Thus even the schedule-specific misses have a simple explanation.

## Reproduction

Run uv run --no-project --with python-sat python -B experiments/NAME.py
for next_pair, next_trade, next_free, next_all, next_seven, next_check.
Adjacent JSON has hashes, keys and caps. Each query has 30000 conflicts,
None means unknown. Check original pinned fit in each main search
before refitting. Trade uses prechecks then fixed-root search.
All positive cases checked again with physical decks by next_check.
No independent UNSAT proof checking.

## N2180

Refit all seven next reads simultaneously (E1[50], W2/E3/W3/E4/W4/E5
at 25). Fresh solver per case, same cap. Twelve controls per schedule
sample four distinct uniform labels without replacement, preserving
the seven-cell equality pattern and rejecting immediate repeats across
synchronized decks. Seed 2180. Local controls only, no frequency matching
or significance claim. 11/12, 11/12, 9/12 controls SAT, rest unknown.
All real fits SAT, 36/36/34 heads. Frozen keys admit 5/7, 3/7, 2/7
actual further reads respectively, none admits W3[26]=19. These probes
were exposed. Readability permits many possible outputs per position.
