# N32 — circular seriation for the unchanged shared-keystream model

## Model, distinction and falsifier

N31's original invalid-budget run stays unchanged. Test a substantively different
direct geometric recovery method, not a repaired conflict limit or longer SAT run.
The cipher family is EXACTLY N30/N31's arbitrary shared83permutation q, arbitrary
synchronousK[i], all first symbols, and contiguous active windowL<=30. No header,
panelphase, realignment, language score, noncontiguous support or changed cap.

For each training column collect DISTINCT raw labels, map by qand sort positions
around the83circle. Its shortest covering arc has span83-largest_circular_gap+1
positions. Existence of some shared phase Kfor this column is EQUIVALENT to
span<=30. Minimize sum_columns(max(0,span-30)^2). A zero-cost qtherefore supplies
an exact compatibility witness after a phase is selected per column. A nonzero
best cost is heuristic UNKNOWN, never an exclusion. No language meaning follows
from zero cost; arbitrary phases and nonunique qremain serious limitations.

## Fixed inference and independently enforced budget

Use one training-only spectral initialization as in N31: co-column pair matrix
plus0.01smoothing, symmetric degree normalization, second/third-largest
eigenvector phase ranks; rotation/reflection normalize for reporting.
Restart0uses that order. Restarts1..7each perturb it by16seeded adjacent circular
position swaps. No other eigenvector/start family or posthoc seed selection.

At most8restarts x50,000proposals per dataset. Each proposal swaps adjacent
circular positions with85%probability (direction equiprobable), otherwise two
uniform distinct positions. Minimize only the training penalty, temperature
10->0.01geometrically over each restart. Record proposal/acceptance counts and
every restart-best key/cost. Stop immediately on the FIRSTzero-cost key,
including a zero-cost starting key; same rule and maximum budget everywhere.
120second safety check BEFOREeach restart (not a hard interrupt inside a
restart); UNKNOWNif exhausted without a witness. Hard proposal counts come
from the explicit loop and are checked independently, not a solver API flag.

Freeze returned qbefore phase selection/evaluation. For every training column
enumerate all83phases whose expanded positions lie in0..29. Choose the phase
with maximum circular distance from the nearest INVALIDphase, ties lowest
phase: a fixed center-of-feasible-phase estimate, not suffix selection. All
choices must replay training literally. No new Kfor unseen positions is fitted.

## Data, evaluation and recovery gates

Sole analysis input data/corpus.json, ALL1036canonical symbols loaded unchanged.
Coordinates zero-based/header-inclusive/half-open. Constrain688first-two-thirds
cells per panel; all target values previously exposed, retrospective not blind.
Of348suffix cells,131have a position with some trained phase and217have no
trained phase (UNIDENTIFIED_K). Report EVERYcategory; no silent truncation.

Only34of the131cells share a phase trained on at least5panels. The remaining
97have sparse phase information, often a single training cell; unrestricted
Kis not identified merely by knowing q. Predeclare the34dense-phase cells as
the structural prediction gate; still record all131membership outcomes and
all217unidentified cells. Membership means the true raw value lies in the
frozen predicted set of30cipher labels; it is not character/plaintext recovery
or evidence supplied by an always-yes binary classifier.

Eight NEWfull1036cell plants: random q, independent uniform plaintext positions
0..29, nonconstant sharedKwith increments30..53(no raw doubles). No unavailable
input/key/seed replacement. Require zero training penalty AND>=90%dense-phase
membership (at least31/34)in EACHplant before any Noita/control search. Compare
exact normalized planted qdiagnostically, not as a full-key identification
claim. These gates calibrate geometric compatibility/predicted support ONLY,
not language recovery. If any gate fails, stop without target/control fits;
no new seeds or gate repairs after evaluation.

## Controls and preflight

16global raw-label permutations preserve all copies/equality/isomorph patterns,
histogram shapes/lengths/alphabet/no doubles. The family and geometric objective
are exactly invariant under corresponding qrelabelling. If admitted, run them
with SAMEmaximum proposal/selection budget. Search outcomes may differ by seed;
no rank/p-value or positive target signal follows. No control resampling.

Before full fits:64tiny n5cases checked against all120q, including an impossible
triangle that survives N30's degree bound;32n5/n7cycle-recovery plants atL2with
exact normalized q;100random short streams/keys comparing arc penalty and direct
phase enumeration;1000random swap/cache differences; explicit proposal-budget
and early-stop-count checks on fixed fixtures. Independent circular deque/phase
enumeration must agree that zero cost iff all columns admit a phase. Known
positives never authorize an exclusion from heuristic failure.

Seed2026102731;tinydata base+i;cycles base+100+i; fullplants base+200+i;
test fixtures base+300; rawcontrols base+400+i; fitseeds base+500+i(fullplants),
base+600(target),base+700+i(controls). Restart seeds add1000*r; perturbation
uses PythonRandom with that seed, annealing NumPyrandom with same seed.
Maximum25fullfits (8plants+target+16controls),10million proposals. Preserve
original outputs. No external SAT solver/proof logging, no changed N31artifacts.

Independent checker imports no fitter/optimizer: direct phase-table validation,
full restart keys/costs/proposal limits, spectral residual/ranks, deterministic
resource-free plant/control regeneration, frozen phase choices/all suffix masks,
tiny exhaustive/cycle recovery and every admission/UNKNOWNdecision. Record exact
corpus/code/key hashes, ledger and python -B verify.py. The full solve still
requires historical mechanism/key/all9meaningful panels and independently
distinguishing solution replay; this structural search alone cannot supply it.

### Pre-fit implementation details

NumPy randomness is explicitly RandomState/MT19937, not Numba's internal RNG.
For each restart pre-generate arrays of50000proposal types(uniform<.85), first
positions, equiprobable directions, offsets1..n-1, and acceptance uniforms, in
that order. Adjacent uses direction, uniform swap uses offset; record schedule
SHA256. The Numba kernel consumes at most that array length and increments once
per proposed swap. It uses delta costs only on incident columns and retains the
first strict best, with immediate zero stop. The independent checker replays
100short schedules and all small-case fits without that cache/optimizer, and
checks all full restart counts, schedule hashes and best/final keys literally;
it does not replay every full-sized Metropolis trajectory. Compilation of the
cost evaluator occurs before the safety clock; compilation of the kernel has
already occurred in preflight. No compiled cache file is written. These details
were fixed before any full-sized fit and introduce no new search variant.
