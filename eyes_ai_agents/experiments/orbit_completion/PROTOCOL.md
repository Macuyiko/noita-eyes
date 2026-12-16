# N47 — two-orbit completion-capacity constraints, separate from N46

## New question and exposure

N46's frozen stride-2 eight-token test returns SAT_SUBSET for every eligible
Noita top. These are necessary-subset witnesses, NOT compatible full keys.
Diagnostic inspection of the stored answers finds all 74 use exactly 26 even
selector residues and zero odd residues. Such PARTICULAR witnesses cannot
extend to the observed 83-label coverage: the other 41-card reserve orbit would
be inaccessible. This does not refute other subset placements or stride 2.
Preserve all original N46 answers, budgets and gates unchanged.

N47 asks a new exact necessary-condition question: do any placements of those
SAME eight rows admit the selector-capacity split and token occupancy required
by ALL 82 initial reserve tokens? No language, supplied alignment, key completion,
larger row subset or increased per-top node budget is authorized. Every target
value and N46's outcomes have been exposed. This is retrospective deduction,
not a blind prediction or an independent ciphertext observation.

Execution requires N46's full independent audit to pass first. A pending audit
does not authorize this experiment's target search.

## Unchanged candidate model and rows

Shared unknown 83-card reset, fixed initial top H, nonzero selector ranks,
swap selected card with top, emit, rotate reserve slots by stride 2, globally
at most 26 active selectors, ordinary first symbols. This is only the surviving
gcd(stride,82)=2 class from N46, not a new historical mechanism claim.

Recompute ALL token occurrence sets O_b={2*t mod82} from prefixes and H.
Sort by decreasing distinct residues, decreasing occurrences, then raw label;
take the same first eight rows and anchor their first q=0. The chosen rows must
match the unchanged N46 selection exactly on every target/control branch.
The other 74 rows enter only a new necessary CAPACITY bound, not a geometry fit.

## Exact extra necessary condition

Reserve residue parity is invariant under stride 2. A full q permutation puts
exactly 41 tokens in each parity. A token with richness r_b=|O_b| assigned parity
p needs at least r_b active selectors in that orbit. Let a and b denote the
TOTAL possible even/odd selector capacities, with a+b<=26.

At a partial assignment of the selected rows, let e/o be the number of used
positions in each parity; let E/O be the numbers of even/odd positions already
in the required union. For every remaining token (including unselected rows),
compute its richness. A possible capacity pair must satisfy:

- 0<=a,b<=41, a+b<=26, E<=a and O<=b;
- e<=41, o<=41;
- every remaining richness is <=max(a,b);
- the number of remaining tokens with r_b>b is <=41-e (forced even);
- the number with r_b>a is <=41-o (forced odd).

With exactly 82-(e+o) remaining tokens these conditions are sufficient for a
PARITY-only allocation with the required slot counts. They are merely necessary
for geometric translated-pattern feasibility. Zero-richness tokens need zero
capacity and must remain in the occupancy counts; do not discard them. No
blanket all-orbits-covered assumption is needed: the actual full pattern list
supplies the bounds, including cases with incomplete raw coverage.

If no capacity pair survives, prune. Assignments already made satisfy their
pattern membership through the concrete union, so their richness needs no
separate eligibility test. Enumerate a=0..26 and b=0..26-a, both increasing;
accept the first feasible pair, without fitting or selecting capacities from
plaintext. Record the deterministic predicate's counters.

## Frozen search, outcomes and budgets

Use N45's fixed-row, increasing-position depth-first traversal and fully failed
state memoization. First row at 0. Unchanged injectivity and union-cardinality
pruning precede the new capacity predicate, at root and after each legal union.
Use all richness values EXCEPT the first depth already assigned rows. The
remaining constraints depend only on next row, used positions and union, so
only completely failed states may be cached. Interrupted states remain unproved.

Count root and EVERY attempted position before executing it, including used/
union/capacity prunes. Hard 500,000 tests per H; no wall timeout, additional
restart, larger subset or retry. An answer completing at the cap is valid;
needing the next test is UNKNOWN_BUDGET. Record calls, tests, each prune type,
cache state hashes, ordered transcript and capacity-pair checks separately.

- UNSAT proves this necessary subset+capacity system impossible for THAT H.
- SAT is only UNKNOWN_FULL_MODEL; untested geometric constraints may fail.
- Budget exhaustion is UNKNOWN, never exclusion or compatibility.

Only all 83 exact direct-top-zero/UNSAT certificates justify exclusion of this
stride class. Combined with separately verified N46 other-class certificates,
that could exclude its fixed-stride cap-26 family. Preserve N46's original
UNKNOWN rather than editing it into an exclusion.

## Input, controls and maximum work

Sole analysis input data/corpus.json, all 1,036 canonical cells, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates zero-based/header-inclusive/half-open. Use only each first
floor(2*n/3) cells, 688 total. Load suffixes only for source/control integrity;
no suffix constraint, letter fit or supplied plaintext equality.

Identical policy for Noita and the unchanged 16 N44 raw controls. Bind all raw/
prefix/control/context/histogram/equality/no-double hashes and retain all
outcomes. Maximum 17*83*500,000=705,500,000 NEW position tests, separate from
prior proof replay. No p-values or independent-replication claim.

## Frozen preflight before any new target search

SHA256 seed namespace N47|2026102847|role|i|H, first four digest bytes big-endian,
masked to 31 bits, as N46. New keys must be checked against N41/N42/N44/N45/N46
and each other before fits, without replacement. Preserve every failure.

1. Reverify source-bound N46 preflight/class/conjugacy and full result audit.
   No changed N46 producer runs or rewritten reports.
2. 128 capacity fixtures, Random(seed('capacity',i)): m=4 for even i, 6 for odd;
   cap=m//2; sample m richness values uniformly 0..m//2+1, sort descending;
   choose depth uniformly 0..m, sample that many distinct positions, then sample
   a union size uniformly 0..m and that many distinct positions. Compare the
   exact capacity predicate against exhaustive capacity-pair AND remaining-token
   parity assignments with exact orbit occupancy. These synthetic states need
   not be physically reachable; this checks predicate logic, not key recovery.
3. 64 degree-5 stride-2 tiny cases, one Random(seed('tiny',0)) stream, same
   recipes as N46: first 32 random initial decks/2 active ranks/3x12 uniform
   selector inputs; last 32 arbitrary no-double panels of that shape. All 5 H,
   all 4 token rows, cap 2. Compare exact complete results with all 4! physical
   reserve-order decodings with anchor 0; tiny UNKNOWN fails admission.
4. 16 new degree-83 stride-2 uniform26selector plants, Random(seed('positive',i)),
   random initial deck then 26 distinct nonzero active ranks then canonical
   panel lengths. Verify every full true-key token law, all row sets, richness/
   orbit occupancy and raw coverage. Search true-H frozen eight-row necessary
   system WITHOUT truth; all must be SAT within SAME 500,000 tests, otherwise
   NO target search. This is subset-calibration, not complete key recovery.
5. Recheck N45's unchanged 0/1/7/8 budget and corrupt-witness fixtures for the
   unchanged reference solver. For new solver, re-run tiny corpus 0 at limits
   0,1,7,8 and compare every status/counter to independent traversal. Add explicit
   partial-capacity witness negatives: wrong mask, duplicate q, absent feasible
   capacity split, wrong remaining-token list and wrong occupancy. No incomplete
   witness may be promoted to a full key.
6. Sixteen global renamings of first positive, Random(seed('rename',i)); transport
   ALL token rows/richness and the selected eight's original order/H. Verify
   unchanged capacity predicate/search status and geometry witnesses; this is
   transported-subtest invariance, not default label-tie-selection equivariance.

## Independent audit and goal boundary

Checker imports no new producer/fitter: independently derive clock-2 inverse
tokens, literal richness, exhaustive parity feasibility and position-table
mechanics. Use explicit frozenset unions, independently ordered capacity
enumeration and independent cache; reproduce ascending transcripts/counters
and re-enumerate every claimed UNSAT in reverse position order. Validate SAT
subset placements and existence of a capacity split directly. Replay all prior
N46/N45 dependency certificates used in any combined exclusion.

Record exact input/key/code/control/selection/proof hashes and null target key.
Do not change this method after evaluation or overwrite failed gates. Append
ledger, update only reviewed ledger manifest hash, run python -B verify.py.
Even a complete narrowly specified family exclusion does not supply historical
mechanism/key, meaningful nine-panel plaintext or independent solution evidence.
