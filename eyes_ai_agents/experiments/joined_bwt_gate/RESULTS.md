# Joined-panel direct numeric cyclic-BWT format fails in the four frozen assemblies

This addresses a precise untested scope from N260: one joined last column, not
one column per panel. Orders are engine E1,W1,E2,W2,E3,W3,E4,W4,E5 and N248 trail
E5,E1,W1,E2,W2,E3,W3,E4,W4. They are cyclic rotations, not independent clues.
Both full first symbols (h0) and exactly one omitted per panel (h1) were tested.
The marker result motivates this hypothesis but does not establish a body cipher.
Numeric ascending0..82 collation, no sentinel, no added stage or fitted key.

All four actual columns have count GCD1 and fail for EVERY primary row. A valid
gcd1 column must come from a primitive text: repetition multiplicity would divide
all symbol counts. Its stable LF permutation must then be one full-length cycle.
The recorded cycle partitions are:

| Order | First-cell policy | Column length | LF cycle lengths |
|---|---|---:|---|
| engine | h0 | 1036 | 634, 280, 82, 1, 16, 5, 6, 3, 3, 1, 4, 1 |
| engine | h1 | 1027 | 1026, 1 |
| trail | h0 | 1036 | 741, 153, 134, 2, 3, 1, 2 |
| trail | h1 | 1027 | 881, 104, 11, 3, 11, 15, 2 |

The independent checker uses sorted indexed occurrences instead of cumulative
frequency counts to reconstruct LF and validates every cycle edge and source
panel span. It also constructs the inverse rotation table for all actual and
control columns. All candidate rows receive the symbol-count necessity; rows
passing that filter receive full forward BWT and requested-row checks. Thus all
4126 actual primaries and4126 control primaries are independently checked.

The same four assemblies of the pinned raw copy/bigram-preserving control also
fail. This is not a p-value or source-rank evidence. Numeric collation is the
tested feature; no arbitrary alphabet ordering, other panel permutations or
global rotation scan was selected after seeing results.

Before actual evaluation, all1092ternary candidate columns of lengths1..6 check
the gcd1 criterion against explicit inverse/forward format validity at every
primary. Two83-symbol full-length known BWT inputs1036/1027 have a unique zero,
recover exactly at their supplied primaries and pass the gate. Constant6 and
012012 periodic positives have multiple LF cycles and deliberately return
UNKNOWN_PERIODIC_COUNTS rather than false exclusion. Invalid01rejects. These
are format mechanics/recovery checks, not cipher-key or language recovery.

Post-evaluation descriptive detail: h1engine has cycle lengths1026and1. Its
singleton is joined index841, W4 raw position47, value66. This coordinate is
independently traced through the explicit panel spans. It is still INVALID for
all primary rows. No cell removal, sentinel insertion, ordering change or
plaintext optimization was evaluated. The near-cycle is not evidence of an
extra marker or permission to repair the data; any such hypothesis would be
post hoc and require a separately justified test and suitable controls. The
other actual/control cycle partitions remain recorded, with no significance claim.

Exact scope: these two orders, two framings, unchanged data, numeric collation
and one direct ordinary cyclic BWT column. Unknown alphabet order, other assembly
rules, sentinel formats, additional codecs and general compression/ciphers remain
outside this exclusion. No primary, text, language, key or mechanism is recovered.

All1036 sole data/corpus.json symbols loaded unchanged;1036or1027candidate cells
explicitly retained. Raw coordinates0based/header-inclusive/half-open. LF indices
are separately named0based joined-column offsets; result.json records every
conversion span. All target/header/control data previously exposed, no untouched
holdout. Exact corpus/trail/control/plan/code/column/known-plant hashes are saved.
No old code or research log imported. Reproduce run.py then check.py with uv
Python-Xutf8-B. Exact result/checker hashes and singleton coordinates: check.json.
