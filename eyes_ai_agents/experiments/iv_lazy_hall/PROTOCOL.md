# N203: joint unknown-key lazy Hall membership solver

Frozen before proof fixtures/source generation/native fitting. Same N188 IV/
common83reset/non-top emit-swap-arbitrary82reserve/sharedsupport<=30. JOINT
unknown u/G/A; no supplied true head/edges/letters/crib/language/cycle restriction.
No all-head scan or continuation of a previous timed-out native state.

New master: M[t,x] binary and exactly-one Z[u]; selected u has M[t,u]=0.
Every selected-head normalized observation requires its M[t,x]. Native counters
enforce EXACT cap positives per row. This is WLOG for EXISTENCE under support
<=cap: any valid G/A can enlarge A to cap among n-1 available labels; generated
M then has exactly cap entries at every time and preserves all positives.
This padding does not identify the historical/minimal support or preserve every
individual key. Initial variables=n*T+n, no G-edge variables or full recurrence.

Each plain MiniCard solve gives u/M. Apply N202's full shifted-column signature
matching on all n-1 labels. If matched, construct G (dummy u fixed) and A=M[0],
return mechanical SAT witness. Otherwise choose the least numeric signature
with tail set S larger than neighbor set N. For EVERY x in S,y outside N among
non-u labels, choose the FIRST mismatching time t. Let e_ab mean equality of
a=M[t+1,x],b=M[t,y]. Cache unordered variable pairs; encode e<->(a==b) with
four clauses. Add guarded Hall clause -Z[u] OR all these e_ab. Any valid new
matching for the SAME head must use an edge S->outside N and hence make its
selected witness equal. Other heads retain freedom via the guard. This cuts
only membership assignments, NEVER all partial keys because one M failed.

Selection/budget: deterministic lowest signature, ascending labels/time/pairs;
one native plain solve per iteration, no assumptions/solve_limited/conf_budget,
random restarts/phase hints/alternative cuts. At most5000 cuts then UNKNOWN.
Each full job one fresh process with120s PARENT wall limit from before Popen;
includes startup/base load/solves/cuts/extraction/serialization. Same byte-copied
N192 process policy: subtract launch time, kill AND reap at timeout. Nonzero
exit discards even printed SAT. Native UNSAT is UNSAT_UNVERIFIED, no cipher
exclusion. Record all candidate M and Hall witnesses/new equality links/clauses
with flushed JSONL stdout, stages and hashes; incomplete final line not evidence.

Runtime pinned N192 Python3.11.14/python-sat1.9.dev17/MiniCard plain backend,
launcher/base/solvers/native hashes exact. Preflight zero/no launch; spin1s
kill/reap; native PHP30->29 nativeAtMost1 at1s kill/reap/SOLVE_ENTER required;
one30s batch64Boolean seed203800,128signed-card fixed assignments203700,
32tiny cipher jobs (first16physical positive203900+i, rest arbitrary no-double
203900; n4,two length7,cap1/2) vs independent exhaustive allu/G/support oracle.

Before native jobs: exact proof fixtures n2..4,T1..3,allheads,allcaps0..n-1,
ALL exact-row-cap tables with dummy0. For every Hall failure, check selected
cut against ALL valid permutation/support-generated tables for every head,
including other-head guard. Equality truth table all8 assignments. Padding
check all tiny G/A/caps. Code/hash receipt required before native fitting.

Fresh full sources203001/203002: random83deck/arbitrary82reserve/30selectors,
randomIV/IIDuniform selectors at original nine lengths; no rejection/replacement.
Related global views203101/203102, not independent sources. ALL4 must return
independently verified joint unknown-u/G/A prefix witnesses before target fits.
No truth enters job files. All4 receive120s regardless of earlier source failure.
Controls/actual fits UNRUN if any fails. Even a pass requires separately frozen
actual/matched-control admission protocol; no implicit target experiment here.
Freeze returned keys before348suffix diagnostics. Compatibility is not literal
historical key/character recovery, and suffix membership is not plaintext.

Independent audit: proof oracle, source RNG/physical rows and true-key master
admission; exact base tagged-frame hashes; EVERY complete trace candidate's
dummy/count/observed constraints, Hall neighborhood, first mismatch, equality
cache/allnewCNF and guarded clause; all selected-head cuts retain supplied
source truth. No replay claim for all historical native clauses on every
intermediate model. Final keys physically replayed if any. Verify runtime
clean-exit/parent deadlines/stages/kill/reap, no target jobs. Damage checks for
guard/equality/trace/job/source required. No producer imports in checker.

Sole full1036 data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
all previously exposed, unchanged. Job prefixes originalfull[0:floor(2*n/3))
9IV+679body,348suffix outside fitting. Coordinates zero-based/header-inclusive/
half-open, body t=fullpos-1. No Noita mechanism/key/language/meaning established.
