# W4[67]: exact forecast breadth for a fixed compact rule

**The left history gives almost no predictive information about which W4
label will partner each E5 label on the right.** For the named Mongean
rule with independent local entry decks, 2,314 of 2,324 individual
source/target pairings are physically possible. This is an exact count
on the Eyes, not a search estimate: constructive lower and deductive
upper sets coincide on every query. It does not count joint maps.

| Distinct right-side E5 query | Number of queries | Exact W4 choices per query |
|---|---:|---:|
| Never seen in the left E5 window | 19 | 83 |
| Seen on the left, other than the first right read | 8 | 82 |
| First right read (34, also seen on the left) | 1 | 81 |

The two slot moves (rotation by 37 and head-zero Mongean) have no fixed
slot. A label's old W4 counterpart therefore cannot remain its partner
after the insertion. The first read following the insertion cannot equal
the inserted card: after a nonzero-head read the old 37-slot read window
is disjoint from the new one; after a zero-head read the old slot zero is
outside the new window. For E5[66]=34 these rules exclude **57**, its old
partner, and **21**, the inserted W4 card. The true W4[68]=8 was one of
81 physically possible labels. The ten excluded options in the table all
follow from those two rules. There was no additional marginal forecast
from the co-occurrence structure, before or after the split.

## Design and verification

Follow N1068's local head-identity hypothesis, not its fitted keys. Fit
E5[33:99), W4[34:68) and E4[46:65); do not expose W4[68:101) or the
right-side E4 triangle to the search. The E5 right stream is supplied as a
covariate. Selectors before and after the insertion are shared with W4,
except for the extra W4 tick; E4 shares only its left segment. Entry decks
are independent. This is a conditional retrospective forecast on already
studied alignments, not straight-ahead prediction from raw panel starts.

For each candidate E5 trigger schedule, collect the possible starting
slots of every E5 label, with an injective matching. At the insertion the
W4 deck is pinned wherever E5 was linked on the left, plus the inserted
read itself. For a right E5 label in slot q, its partner must be the W4
card previously in U(q), where U is the inserted move. If this W4 slot
is free, any unused W4 label can fill it. Later common updates preserve
this correspondence. E4 places no further restriction on that W4 slot:
its independent initial deck can realize its left label mapping. The
physical replay explicitly checks E4 as well.

The native search stopped at exact upper-set saturation after 15,003
schedule proposals on Eyes (433 matching schedules, 311 saved charts).
Independent direct Python replay reconstructed full physical decks and
checked all 4,576 newly claimed mode-specific possibilities, including
the complete shared 33+33 trace for each witness. The assertions are
existential and per partner; alternatives do not all describe one key.
Freeze masks to disk before joining held targets. All 28 distinct held
partners were in the witnessed sets. No credit is assigned merely for
admitting the actual map; N1068 already demonstrated joint compatibility.

On two fresh plants, all 25/25 and 26/26 correct held partners were
witnessed. Aggregate lower/upper counts 2,060/2,061 and 2,148/2,151:
four unfilled possibilities on those controls remain unknown, not
excluded. A globally renamed Eyes input independently saturated to the
same counts. It is an invariance check, not a statistical replication.

**Decision:** drop local independent-entry single-partner prediction for
this rule. Any stronger inference must couple the entry decks or predict
a joint property genuinely not supplied by either flank. No claim about
which selector was inserted, a common-reset key, other rules or plaintext.

Run `uv run --no-project python -B experiments/junction_blind_support/run.py`.
The full 1,036-symbol `data/corpus.json` is loaded. Coordinates are raw,
zero-based, header-inclusive and half-open. `forecasts.json` pins code,
plan, input, plant-key and witness hashes; `score.json` pins the forecast
file and joins the held values. The `.witness` files contain the charts,
flags, inserted heads and output assignments needed for literal replay.
