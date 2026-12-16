# Remaining opening candidates fail even without word guesses

All four N906remaining complete-layout aliases are impossible in a
necessary single-card projection, WITH OR WITHOUT the guessed input words.
The word-free failures therefore do not depend on English, alphabet order,
nonce label meanings, shared plaintext or a common initial key. They DO
depend on the exact listed D/S/front-window/update semantics and arbitrary
initial position for each tracked card. This is not a general Naugam-family
exclusion or proof that the rest of the puzzle has been solved.

| Profile | D | Right S | K | First failing panel index | Card | Raw position | Failing panel/card pairs |
|---|---:|---:|---:|---:|---:|---:|---:|
| 7 | 71 | 37 | 37 | 5 | 37 | 82 | 1 |
| 7 | 71 | 37 | 31 | 3 | 62 | 66 | 5 |
| 8 | 15 | 37 | 37 | 0 | 48 | 45 | 9 |
| 11 | 61 | 37 | 37 | 5 | 37 | 82 | 1 |

Panel order is E1,W1,E2,W2,E3,W3,E4,W4,E5. Thus the certificates are
W3card37at82forD71S37K37andD61S37K37; W2card62at66forD71S37K31;
E1card48at45forD15S37K37. These are deterministic empty-set certificates,
not independent statistical replications (some share the same passage).
All9panels and ALL83labels, including unobserved-per-panel labels, checked
at their full corpus lengths. No truncated analysis corpus or key fit.

Single-card projected model: initial card position q can be ANYof83slots.
Raw0may read ANYhead0..82; later heads are0..K-1 (or the separately guessed
singleton when conditioned). At each observed symbol equal to the tracked
card, h=q is required. Otherwise h=q is forbidden; h=q-D can move the card
passively, and any other allowed head leaves its slot unchanged. Apply the
swap then RIGHTrotation. Forward sets enumerate all possible positions in
this EXACTbinary observation projection. An empty set means no physical
deck path can exist, even if each panel had an unrelated starting deck.
Nonempty sets would have been only necessary viability, never a key witness.

At every step, word-conditioned sets are subsets of word-free sets. Both
fail for every tested alias. This closes ALLfrozen N904phrase/layout/offset
cases when combined with its exact prefix screen and N906transport checks.
It does not reject English generally, keyed alphabets, different phrases,
input homophones, arbitrary read sets or other mechanisms. Do not start a
larger arbitrary phrase list to replace these failed guesses.

The underlying one-card suffix principle was already used in N884inside
rootDFS. That old test had ordinary first heads and no guessed words, and
did not run an actual full83key search. N907does NOTclaim a new cipher
mechanism or repeat its root search; it applies a fresh explicit first83/
word-conditioned and word-free parameter scope without native solving.

Controls: ALL64800n5K2length4binary observation/head-domain specifications,
allD/S, all first-domain singleton/full choices, later singleton/full choices,
and all initial positions, checked at EVERYprefix against brute head-sequence
paths. IncludesD0/S0. Full1036N905supplied-source paths survive with its own
60known inputs ANDwithout; actual source positions remain in every domain.
N905negative reproduced (E1card62emptyraw13). No raw-key recovery claim.

Independent audit constructs explicit full physical swap/rotation arrays
for every possible head, then enumerates heads to build transition bitmasks.
It recomputes EVERYforward set/hash/failure/certificate rather than using
the producer's scalar two-destination shortcut. No checker imports the
producer. Source true paths retained. Runtime21.323s<90s;
independent audit7.263s. No native solver, selection tuning or
retry. Initial missing whitespace caused a parser error before execution;
whitespace-only fix/initialfile retained, model/input/budget unchanged.

Fullsolecorpus hash6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All target data previously exposed; no blindforecast/pvalue/language/key/
solution. Exact input/source/code/domain hashes and position-set certificates
in result.json/audit.json. Coordinates zero-based/header-inclusive/half-open.

Commands: uv.exe run --no-project python -B
experiments/naugam_card_viability/run.py, check.py, report.py.
