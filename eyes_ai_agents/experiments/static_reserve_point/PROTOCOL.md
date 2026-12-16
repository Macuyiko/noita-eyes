# N48 — one stationary reserve point plus an 81-cycle, cap26

## Separate surviving construction, not a revised N47

N47 plus N46/N45 excludes all fixed reserve strides (uniform reserve cycle
types) under shared 83-card reset/nonzero cap26/ordinary first cells. It does
NOT exclude unequal reserve cycles. The simplest unequal two-cycle type is
one fixed reserve point and one 81-cycle. Test this concrete surviving model
without inheriting any old assumed-plaintext-operation correspondences.

All target values and previous model outcomes were exposed. This is a new
retrospective exact necessary-condition test, not a blind forecast, a repaired
N47 outcome or a declaration that Noita must use a deck construction.

## Exact model and coordinate representative

One unknown common 83-card initial deck/top H for all nine panels. Select a
nonzero rank, swap with top, emit, apply the same fixed reserve permutation.
Globally at most 26 active selector ranks, ordinary first cells, no extra update,
special header, panel-specific dictionary, homophony or supplied alignment.

By ordinary position conjugacy, choose physical top rank 0, fixed reserve rank
1, and cycle physical ranks 2..82 forward by one in their cyclic order. This
fixes no raw card value or numerical initial deck. All bases fixing top with
reserve cycle type 1+81 are conjugate to this representative. No unequal-cycle
type other than 1+81 is covered; moving output positions remain outside scope.

Let f be the unknown initial token in the fixed reserve position. Token
ownership is determined from raw outputs and H as in N45, independently of
reserve geometry. Every occurrence of f uses the same single fixed selector.
Other tokens have cyclic residue q_b+t modulo 81, with distinct q in 0..80.
If f occurs at least once in training, one selector is spent on that fixed
point, leaving at most 25 for the 81-cycle; otherwise the necessary cap is 26.
Do not charge an unused fixed selector merely because it exists physically.

## Exact bundling of all unknown fixed-token choices

For each H not equal to a panel's first output, derive all 82 token occurrence
sets at clock t mod81. For EACH candidate f among those 82 tokens, remove f,
then sort the remaining 81 rows by decreasing distinct residues, decreasing
occurrences, then token label; freeze the richest eight (all three cyclic rows
in degree-5 fixtures). Anchor the first selected cyclic q=0.

Bundle f hypotheses ONLY when their ordered selected token rows AND their
remaining cyclic selector cap are identical. Retain the full explicit member-f
list and bind each member's occurrence count/selector cost. Enumerate groups
by increasing smallest member f. Reconstruct all choices before searching any
group; no score-based group choice or omitted H/f hypotheses.

For the canonical prefix, observing all 83 raw labels implies every initial
reserve token was selected at least once: any non-H card's first appearance
must select its original token. Therefore every f costs one selector. With
identical cap25, at most nine distinct row sets occur: removing one of the
first eight replaces it with row nine; removing any other token leaves the
original richest eight. Verify rather than assume this coverage property for
every target/control H. Small incomplete fixtures may have more cap-split groups.

Reuse unchanged N45 exact injective-translation union DFS on the selected rows,
modulus 81 and cap25 (or cap26 for a genuinely unobserved f in fixtures). Same
increasing row/position order, first q=0, fully failed-state memoization and
hard 500,000 position tests per DISTINCT group. Check the cap BEFORE root and
every attempted position, including used/pruned positions. No wall timeout.

This is an explicit new 82-valued key parameter. Maximum nine group budgets
per canonical H are NOT a larger budget secretly assigned to N47's original
class-2 test; that different model and its original results remain unchanged.
Target and controls receive the SAME complete grouping and group budget.

- Complete UNSAT subset refutes ALL f choices in that exact group for that H.
- SAT is necessary-subset compatibility ONLY, never a full key or q completion.
- Exhaustion is UNKNOWN, never exclusion or compatibility.

Full model exclusion requires all 83 H hypotheses and all 82 f choices under
every eligible H to be covered by independently verified direct-zero/UNSAT
certificates. Any unrefuted member keeps its exact H/f scope UNKNOWN. Do not
increase subset, change clock/cap/grouping or extend budgets after evaluation.

## Input, controls, source integrity and hard maximum

Sole analysis input data/corpus.json, all 1,036 canonical cells, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Zero-based/header-inclusive/half-open coordinates. Only the first floor(2*n/3)
cells per panel, 688 total, enter constraints, including ordinary first cells.
Suffixes load only for source/control integrity; no new suffix calculation,
language/letter fit or supplied plaintext equality.

Same complete H/f grouping/search for target and unchanged 16 N44 raw controls,
with original seeds and every context/copy/equality/labeled split histogram/
no-double binding checked. No replacements or discovery p-values.

Maximum canonical new work: 17*83*9*500,000 = 6,349,500,000 position tests;
direct top-zero rejection and bundled exact completion reduce actual work.
Record per-group and total work, all group memberships, original token patterns,
source coordinates, digests, UNKNOWNs and witnesses. No unlogged continuation.

## Frozen preflight before any target constraint search

SHA256 seed namespace N48|2026102848|role|i|H, first four bytes big-endian and
masked to 31 bits, as prior experiments. Domain-separated new keys; explicitly
check serialized initial/selector pair hashes against N41/N42/N44/N45/N46/N47
and each other, and record the new actual base-permutation hash separately.
Do not use a changed base hash alone to call an exposed initial/selector pair
fresh. Preserve failed gates without retry or replacement.

1. Prove and exhaust position conjugations for degrees 4..9 for every choice of
   fixed reserve point and every cycle ordering on the other reserve positions;
   count each base once, not duplicate cyclic representations. For every base
   verify every top swap and every position. Position conjugacy fixes top, not
   raw initial card labels. Retain complete counts/digests.
2. 64 tiny known-key cases, Random(seed('mechanics',i)), degree5 for even i/7 for
   odd: random initial deck, three distinct active nonzero selectors, two
   25-cell uniform input panels. Verify literal physical output, token ownership,
   the stationary token's constant selector and every cyclic q+t law. Do not
   require fixed selector activation or full raw coverage in these cases.
3. 64 degree-5 cases from one Random(seed('tiny',0)) stream: first32 random
   initial decks/two active nonzero selectors/three12-cell uniform input panels;
   last32 arbitrary no-double raw panels of that shape, first uniform0..4 and
   later choices excluding predecessor. Enumerate all five H and every f; use
   ALL three cyclic token rows, fixed-selector cost from actual occurrence.
   Compare exact group results with all 3! cyclic reserve orders at anchor0
   and literal physical decode under canonical base1+3. Tiny UNKNOWN fails
   admission. Verify exact group membership covers every f once, no omissions.
4. 16 degree-83 positives, Random(seed('positive',i)): sample common initial
   deck; selectors=[1]+sample(2..82,25); canonical panel lengths with uniform
   choices from that list. Check true fixed-token identity, full supplied-key
   mechanics, all occurrence/selector-count/clock patterns, actual raw coverage.
   Run ALL groups at the supplied TRUE H, with unchanged grouping/budgets and
   no f/q truth inside search. The group containing true f must be SAT within
   500,000 tests; all sixteen must pass before any new target/control search.
   This is conditional necessary-subset calibration, not H/f/full-key recovery.
5. Recheck N45's original 0/1/7/8 budget and corrupt-witness fixtures; forward
   limits0/1/7/8 through each grouped degree-5 screen on tiny corpus0. Corrupt
   missing-f/duplicate-f membership, wrong fixed-selector cost, wrong modulus,
   duplicate q, wrong union and over-cap witness cases must be rejected.
6. Sixteen raw global renamings of first positive, Random(seed('rename',i));
   transport H, f and the ALREADY selected row order/member-f grouping for its
   true-f group, verify source residues, selector cost and feasibility unchanged.
   Not a claim of default label-tie/group-selection timing invariance.

Require all preflight gates, positives, source hashes and original N47 audit
bindings before target search. Record failures and zero target fits if blocked;
do not reinterpret positive budget failure as an exclusion of this construction.

## Independent audit and full-goal boundary

Checker imports no new producer/fitter. Independently derive inverse ownership,
incremental clock81, stationary-selector costs and all f-group memberships;
reconstruct every selected row and source occurrence from raw input. Use literal
position-table mechanics, independent tiny physical decoder, frozenset forward
transcripts/counters and reverse-order complete UNSAT enumeration, reusing the
unchanged source-bound N45 checker. Each certificate must name exact H/f scope.

Record exact input/key/base/code/control/group/proof hashes; null target key.
Preserve N47/N46/N45 original reports. Append scoped ledger, update only reviewed
ledger manifest hash, run python -B verify.py. Even a complete 1+81 exclusion
would leave other unequal cycle types and broader ciphers open, and would not
recover historical mechanism/key, meaningful nine-panel text or independently
distinguishing solution evidence required by the active full solving goal.
