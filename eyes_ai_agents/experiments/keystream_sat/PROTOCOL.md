# N31 — exact global consistency of N30's surviving shared-keystream model

## Unchanged model, new method

N30's degree bound survives atcap30. Keep that result unchanged. N31 tests
global consistency of EXACTLY the same family, not a new cap/phase/schedule:

    (q(c_panel[i]) + K[i])mod83 in[0:30)

q is any shared83permutation; K is any shared synchronous keystream. All
first symbols included; common position0; no crib, panelphase, omission,
realignment, noncontiguous active support or language fit. Checking cap30also
covers smaller nested windows. A SAT key proves compatibility, NOT historical
key recovery, meaningful plaintext or unique identification. UNKNOWN is not
excluded. An UNSAT result is not an exclusion until its proof independently
checks against the exact input CNF and encoding scope.

## Encoding and symmetry

One-hot variables Q[c,x]for q(c)=x, and T[i,k]for K[i]=k. Qhas exactly one
true value per label AND per position (permutation). Each phase row has
exactly one true value. Use sequential-counter exactly-one constraints,
with explicitly allocated auxiliary IDs. For each training cell c at i,
and each x in0..82, add:

    not Q[c,x] OR (OR T[i,(p-x)mod83] for p in0..29)

No language/graph-degree heuristic constraint may be added. q(0)=0fixes the
rotation gauge. q(1)in[1:42)fixes reflection: q->-q and K->29-Kmaps active
positions p->29-p. Both gauges preserve existence; independently validate
true synthetic keys after normalization, without supplying them to search.

## Fixed search and proof requirement

Pin python-sat1.9.dev17, Glucose3, default search otherwise.
20,000conflict budget per solve AND120wall-second safety interrupt. UNKNOWN
on either limit; no larger timeout/conflict budget, restarts or new phase hint.
Record versions, statistics, time, CNF/proof/returned-key hashes. Preserve
original reports and any proof files. SATwitnesses independently replay all
training cells. UNSATproof is checked as DRUP/RUP using a separate watched-
literal unit-propagation implementation. Deletion records may be ignored
soundly (retaining already proved consequences); any non-RUP addition or
missing checked final empty clause means UNVERIFIED, not excluded. A proof
checker error/timeout is not a negative cipher result.

The original pre-fit implementation check found Glucose3returns an EMPTY native trace when
the bootstrap CNF is already unit-propagation contradictory. Preserve that
native empty trace, generate only the candidate one-line empty clause `0`,
and REQUIRE the independent checker to prove it by UP from the actual CNF.
Do not append to or alter a nonempty solver proof. A failed candidate remains
unverified. This certificate-format handling does not change any cipher model,
budget or evaluated full-size fit; none had run when the edge case was found.

### Pre-full-fit runtime repair (not a model/search change)

Native proof-enabled PySATbuilds print valid tiny results but then crash at
Windows process shutdown with status0xC0000409. A standalone64solve six-variable
Boolean contradiction batch reproduces the failure, with no cipher input.
Glucose4/CaDiCaL/CPython3.12diagnostics do not resolve it; no accessible ordinary
WSLdistro, Docker daemon or compiler is available. No OS setup was changed.
Preserve exact reproducer/stdout/exitcodes in results/keystream_sat_runtime.json.
Do not count a logically green but crashed pre-fit run as passed.

Disable ONLY the unsafe native proof-file binding; keep Glucose3, all cipher
constraints, the same spectral hint,20kconflicts and120second solve budget.
Native-proof-disabled standalone batches exit normally. For each UNSATanswer,
a separate PURE-PYTHON DPLL certificate producer gets at most20,000nodes and
120seconds, using naive unit propagation and branch-conflict clauses; both
children justify their parent clause by RUP. The original independent watched-
literal checker must verify every addition and final empty clause. No unchecked
UNSATbecomes an exclusion. Certificate timeout/recursion/node limit remains
UNVERIFIED, NOT excluded. Apply this same certificate budget to every UNSAT
plant/target/control. SATwitness checking is unchanged. This replaces the
native proof/empty-bootstrap handling above BEFORE any full-size fits; all
pre-fit gates must be rerun and exit cleanly. Preserve the native failure,
do not retroactively call those earlier runs successful.

One deterministic training-only spectral phase hint: symmetric matrix counting
co-column distinct-label pairs, add0.01to every entry, normalize by sqrt(degrees),
take second/third-largest eigenvectors, sort their atan2phases (ties raw label),
then normalize qrotation/reflection. For each observed training position choose
the phase maximizing supported cells, ties lowest phase. This is only a SAT
phase preference, never a hard constraint, oracle key or suffix-based choice.
Record eigendata and hint hashes; do not try alternate modes/eigenvectors.

## Data, evaluation and limits of prediction

Load ALL1036canonical symbols from data/corpus.json, zero-based/header-inclusive/
half-open. Constrain first floor(2*n/3)cells per panel (688total), freeze SATq/K
before348suffix-cell evaluation. All target values previously exposed,
retrospective. Training positions cover i=0..90. Only131suffix cells share
a phase observed in training; the other217need new unconstrained phases and
MUST be reported UNIDENTIFIED_K, not silently dropped, inferred from suffix,
or assigned plaintext predictions. At the131identifiable-phase suffix cells
report frozen active-window membership, not character accuracy/meaning.

## Gates, controls and exact budget

Before target/control solves:
- 64tiny n5/L1or2cases compared against exhaustive qand phase compatibility;
  every SATwitness and UNSATproof checked independently. Include N30's n5/L2
  triangle that survives the degree bound but is impossible globally.
- 32cycle-recovery plants, n5or7/L2: two rows encode all adjacent pairs in a
  random cyclic order. Rotation/reflection-normalized qmust be recovered
  EXACTLY; all frozen relative-coordinate differences checked. This is a
  designed structural recovery gate, not ordinary83symbol key calibration.
- 64tiny Boolean-CNF checks against complete truth tables, including verified
  UNSATproofs and deliberately invalid proof additions; a bad proof must fail.
- Eight NEWfull1036cell known-compatible plants, arbitrary qand nonconstant
  shared K, L30; per-step Kjump uniformly in[30:54)guarantees no raw doubles.
  Require SATwitnesses satisfying every prefix in all8cases. Exact83q/Krecovery
  is not required or claimed; compare normalized planted qonly diagnostically.
  Validate the normalized TRUEkeys against the CNF BEFORE each fit, separately
  from the hint. No text/key/seed replacement if coverage/recovery fails.

If any full-size plant is UNKNOWN or a gate fails, STOP without target/control
fits. Known-SAT INFEASIBLE is a defect, never a Noita exclusion. A finished
structural capability gate does NOT authorize language translation fitting.

If all gates pass, run Noita and16global raw-label permutations at the SAME
search/proof budget. They preserve all copies/equality/isomorph patterns,
histogram shapes/lengths/alphabet/no doubles; the family is exactly invariant
under such renaming. Agreement is an invariance check, NOT significance or
independent replications. UNKNOWN outcomes may differ operationally; no control
resampling or score rank claim. Maximum25full-sized solves (8plants+17target/
controls), plus the fixed tiny/cycle/proof gates. No actual-solution claim
without meaningful complete text and independent construction/meaning evidence.

Seed2026102730;tinydata base+index; cycleplants base+100+i; BooleanCNFbase+200+i;
fullplants base+300+i; rawcontrols base+400+i. Solver has no extra random-seed
search. Independent checker imports neither solver/runner nor CNF builder:
rebuild the one-hot encoding, validate true/witness keys by physical wheels,
tiny exhaustive compatibility, gauge/cycle recovery, all DRUPproof steps,
training-only spectral residual/phase selection, source/key/CNF hashes and
every admitted/skipped result. Record ledger and run python -B verify.py.

The solving goal remains complete evidenced mechanism/key/all9meaningful
panels and distinguishing validation. This experiment supplies exact bounded-
family consistency evidence only, not a replacement goal or overall blocker.
