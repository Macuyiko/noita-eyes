# N48 stationary-token grouping: exact scope and why it is necessary

This explains the frozen protocol. No Noita plaintext alignment or historical
deck mechanism is assumed, and no previous failed gate or output is revised.

## Geometry and clocks

The representative base fixes physical positions 0 (output/top) and 1, and
cycles physical positions 2..82. Any base fixing output with reserve cycle type
1+81 is position-conjugate to this representative, with the common unknown
initial deck and selector positions transformed by the same permutation.
The canonical rank 1 is NOT raw card label 1; its initial card f is unknown.

For a fixed proposed initial top H, attach one token to each initial reserve
card. A selected reserve card transfers its token to the former top, while
the new top carries no reserve token. This transfer is determined by the raw
sequence alone. The initial token f at stationary rank 1 therefore always uses
that physical selector when it is selected. Other tokens begin at distinct
cyclic coordinates q=0..80 and are selected at residue q+t modulo 81.

Time t counts EVERY raw cell from the ordinary first output. The base is applied
even after selecting the stationary position. Never remove those cells from
the clock or reset/advance cyclic time based on which token was selected.
Each panel starts again at t=0 with the same unknown initial deck.

If the stationary token occurs in training, selector rank 1 must be active and
uses one of the global 26 selectors. Its selector is disjoint from all cyclic
positions, leaving at most 25 for their translated-pattern union. If it has
no training occurrence, the necessary test must not charge it a selector.
Such a token might require one later, but suffix constraints are not consulted.

## Why all stationary-card hypotheses can be bundled exactly

For fixed H, token occurrence lists and their clock-81 rows are independent of
which token f is declared stationary. Once f is removed, the selected cyclic
rows and residual selector cap fully determine this necessary subset problem.
Different f hypotheses with identical ordered selected rows and cap can share
one exact enumeration. Group membership remains part of the certificate scope;
the certificate does not guess one f or omit the others.

Suppose a non-H raw card has never appeared. It cannot previously have been top:
every noninitial top is emitted when installed. It therefore still carries its
original initial token until its first output. If all 83 raw labels occur in
the prefix, every non-H initial token must have been selected at least once.
Thus every f costs one selector on the canonical target/control prefixes.

With that common cap25, removing a row outside the richest eight leaves those
eight unchanged. Removing one of the richest eight replaces it with row nine.
There are at most nine ordered row subsets, not 82 separate required searches.
Incomplete tiny cases can have different unused-token costs; the implementation
groups by BOTH complete ordered selected rows and residual cap, without assuming
the nine-group bound on those inputs.

## Gauge, necessity and exact terminal scope

Rotating all cyclic q positions and active cyclic residues by the same offset
preserves the 81-cycle, stationary position and top. Hence the first selected
cyclic token can be anchored at q=0. Distinct cyclic q values enforce the
permutation requirement on the selected tokens. The unchanged N45 search tests
whether their translated residue union fits the remaining selector cap.

Every full key for a particular H/f restricts to a legal assignment for that
H/f group's selected rows. Therefore complete UNSAT refutes every member of
the group. SAT is necessary-subset compatibility only: the other 73 cyclic
tokens may still contradict it. There is no full-key or plaintext conclusion.

The full model is excluded only if every possible initial H is directly refuted
by a forbidden first selector 0, or EVERY one of its f choices belongs to an
independently checked UNSAT group. Any surviving or budget-interrupted group
keeps its member H/f hypotheses UNKNOWN. No group is extended or retied after
seeing target results.

## Independent calibration and verification

The producer represents token ownership directly and reorders deck arrays.
The checker derives inverse token ownership, uses incremental modulo-81 clocks,
and physical card-position tables. It independently rebuilds all 82 f removals,
their exact selected rows/costs and group membership. Tiny tests use every
cyclic row and compare all H/f hypotheses with literal full-deck decodings.

The source-bound N45 bitset solver is unchanged. Every resulting enumeration
has its transcript/counters independently reproduced with explicit frozenset
unions; every UNSAT is additionally enumerated in reverse position order with
an independent failed-state cache. Only completely failed states are memoized;
hard position-test budgets are checked before root and every attempted value.
The explicit maximum nine group budgets per canonical H belongs to this NEW
unknown-f model and applies identically to controls, not a hidden N47 extension.

All fresh positive groups at the supplied true H are searched without f/q truth.
Only afterward is the true f's group identified for the fixed admission gate.
That is conditional necessary-test calibration, not unknown-H/f/full-key or
character recovery. The simpler mechanics fixtures deliberately allow an unused
stationary selector and incomplete coverage. Failed positives must stop target
searches, not be replaced or treated as cipher exclusions.

## Boundary of the overall task

The N47 fixed-stride result does not imply anything about this unequal-cycle
type; N48 must supply its own calibrated, audited evidence. Conversely, even a
complete N48 exclusion would say nothing about other unequal partitions of the
reserve positions, moving output positions, larger alphabets or broader deck
ciphers. None of these negative-model tests identifies Noita's language or
meaning, and the full historical solution remains the required goal.
