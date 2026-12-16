# Corrected fixed-insertion parity test

Model:83 distinct cards, one common unknown initial order and fixed insertion
slot k. An input selects current slot r!=k, emits that card, removes it and
reinserts it at k. Input identities are slot identities, no alphabet cap,
language or crib. Four passage hypotheses use only offsets1..length-1 of
E2[39:71]~E2[74:106], E4[57:90]~E5[58:91],
E4[68:102]~W4[71:105], E1[33:50]~W1[33:50]. Equalities
are hypotheses, not observed plaintext. No Caboose or overlapping extra map.

Test three explicit framings: (A) all raw symbols are emissions, shared
initial center H enumerated0..82; (B) raw0 external, raw1 onward emissions,
H enumerated0..82; (C) raw0 external, raw1 records shared initial center66,
raw2 onward emissions. Convert raw coordinates explicitly in each case.

Falsifier: static reserve-token banks must have consistent binary colors.
Tied slot accesses select same-bank tokens. Two repeat accesses to tokens
have insertion distance1 plus the number of distinct same-bank tokens
accessed since their previous accesses. Equal slots imply equal distances.
After merging tied token colors, these give integer linear equations;
their mod2 inconsistency provides a checkable necessary-condition exclusion.
Forbidden initial-center emissions supply direct structural obstructions.
No mod2 contradiction is UNKNOWN/necessary consistency, not a cipher fit.

Budget: all83+83+1 center cases, exact GF2 elimination, no native solver,
no tuning. Controls/recovery: eight fresh physical83-card plants per framing,
using target panel lengths and exactly the corrected tied input positions;
every actual known bank assignment must satisfy every integer equation.
No source key is used for target inference. Tiny all4! decks/all valid4-cell
streams verify bank counting against direct physical slot replay. Independent
checker rebuilds token ownership and verifies each final odd-row certificate
as an even coefficient sum with odd RHS. No key-recovery claim follows from
these controls. Exclusion needs no statistical null, and all cases receive
the same exact procedure.

data/corpus.json only, full1036 cells loaded, no suffix withheld because this
is a necessary consistency test. All data previously exposed. Coordinates
zero-based/header-inclusive/half-open in records; internal payload offsets
are explicitly named. N89's older untrimmed scope remains unchanged; this
is a new corrected-policy test, not its failure rewritten as success.
