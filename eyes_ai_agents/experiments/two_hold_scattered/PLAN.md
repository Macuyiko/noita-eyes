# Arbitrary37-head first-hit relaxation

New inference for N633's unresolved scattered-head case. Keep83 cards,
81 active positions, two holds, one fixed unit rotation and common initial
layout. Read heads form ANY shared subset S of0..80 with size<=37, not
a contiguous interval. Raw0 external,1027 payload cells. No input equality,
language or plaintext assumptions. Hold routing/releases are relaxed away.

For a card c assigned initial active position q, S must contain every
(q-t)mod81 for its first-output times t across panels. A held card requires
no S entries but cannot output at time0. Initial positions must be distinct.
This exactly specifies a necessary first-hit problem, not the full cipher.
Arbitrary S lets a unit-coordinate scaling absorb any rotation stride
coprime to81; this primary test does not cover noncoprime strides or other
payload framings.37 is a specified capability/feasibility point, not a
claimed language alphabet or upper bound on the actual cipher.

Use a finite DFS over initial positions with running head-set union.
Anchor the first E1 payload card at active position0 by common active-
coordinate translation (S shifts with it). State=(remaining cards,used
positions,head union). For a completed UNSAT proof save every branch and
empty-domain leaf as a DAG. An independent checker must verify the root,
every allowed position, child state and cap obstruction. SAT requires a
literal first-hit assignment check; neither outcome identifies a cipher key.
Partial DAGs and UNKNOWN cannot exclude any family.

Budgets per case:250000 states,20000000 candidate tests,120sec safety,
same exact search/order for two fresh physical controls and one target.
Unknown positive controls remain unknown; they are not exclusions or key-
recovery failures because this is only a necessary feasibility test. Direct
true source positions independently certify their compatibility regardless
of search completion. Any completed source UNSAT is an error and stops.
No budget extension, target reseeding or different cap after evaluation.

Controls634000/634001: arbitrary37-head sets and common initial decks,
unit rotation, holding route parity of selected physical position, iid
inputs on those heads and target h1 lengths. No coverage conditioning.
Exact source/input/key hashes frozen before calls. Sixteen n5/L3/two-hold
cases (eight physical sources,eight no-double random traces) compared to
all120 initial layouts and all read-head subsets at specified caps1..3;
this oracle checks the same first-hit relaxation, not full cipher dynamics.
Independent checker validates exact proof DAGs or SAT assignments and tiny
truth. No statistical significance, predictive reserve, native solver or
actual full-cipher/key fit. Full1036 corpus loaded; h1 explicitly1027,
raw zero-based/header-inclusive/half-open, local time=raw-1. Data exposed.

This adapts N166's finite rank-union proof method, not its stronger all-
occurrence clock law; only first occurrences are used and two held initial
cards are allowed. Earlier contiguous-window outcomes remain unchanged.
