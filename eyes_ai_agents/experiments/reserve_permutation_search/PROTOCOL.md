# N50 — joint unknown-top arbitrary-reserve mechanical recovery

## Prerequisites, model and falsifier

Execution requires N49's complete independent equivalence/CNF audit to pass.
N49 validates a formulation, NOT an unknown-key search or native budget.
This new experiment must pass runtime and fresh full-key recovery gates before
ANY Noita/control fit. Preserve N31's unrelated shared-keystream INVALID_TEST.

Same candidate model: common unknown83card reset; nonzero selector from one
global set of size<=26; swap with top, emit, apply one arbitrary reserve
permutation fixing output0. Ordinary first cells. All reserve cycle partitions
allowed. No header exception, extra update, panel-local key or supplied crib.
This is a hypothesis, not an identification of Noita's cipher or language.

Recover H, F=q^-1Rq and A=q^-1(S), which describe the complete mechanical key
up to the already proved arbitrary reserve-position conjugacy. A prefix SAT
witness is compatibility only. Exact structural recovery is required on new
plants before a target fit. No letter/language fit is authorized here.

## Joint H encoding: one solve, not 83 unrelated search budgets

Use all n raw labels as token indices, including a dummy token at unknown H.
F is an n-permutation; A has size<=cap. Add one-hot top variables Z[h]. For a
chosen h force F(h)=h and h notin A. That inactive fixed dummy is not a reserve
card; removing it recovers N49's n-1token formulation exactly. Other inactive
fixed reserve tokens remain allowed; no cycle-type restriction is added.

Use N49's frozen P/C/threshold network on m=n indices and T=max prefix time.
Allocate Z[h]after its variables, in raw-label order. Clause order:

1.All N49base P/C/counter clauses with NO observed units.
2.Exactly-one Z: positive long clause then all increasing negative pairs.
3.For h=0..n-1 emit [-Z[h],P[h,h]],[-Z[h],-C[0,h]].
4.For h=0..n-1 derive all raw token occurrences CONDITIONAL on that h. If its
  first selector is forbidden0, emit [-Z[h]]. Otherwise emit [-Z[h],C[t,b]]
  for every ordinary source cell in panel/cell order, now with b its raw token
  label (not its old n-1index). Keep duplicates. Reset time per panel.

Every full satisfying assignment supplies exactly one h, a fixed inactive dummy,
a valid reserve F and one global active A. Independently remove the dummy,
reconstruct canonical physical deck/base/selectors and replay every prefix.
UNSAT is NOT an exclusion in this experiment: no native proof trace is used.

## Frozen search and the actual budget policy

Pin python-sat1.9.dev17/Minisat22, default search/phases otherwise, no native
proof logging. No spectral/oracle/old-key hint, manual restart, alternate solver,
extra seed, candidate pool or suffix-based selection. One process/one solve per
full dataset. Its joint encoding covers every H, so no outer H selection budget.

The full-dataset budget is a PARENT-PROCESS DEADLINE POLICY: launch a fresh
worker using the current pinned Python environment, then
`communicate(timeout=120)`; on expiration kill and reap that worker and report
UNKNOWN_TIMEOUT with no candidate. The 120seconds include worker startup,
CNF construction/loading, model extraction and result serialization. Source
verification/independent replay is outside search and logged separately.

Do NOT claim a hard realtime bound: OS startup/scheduling and kill/reap can
overshoot the requested interval. Record actual elapsed/kill/reap times and
overshoot, return code, worker-entered marker and exact deadline event. Budget
compliance here means the specified parent timeout/termination policy really
ran and no interrupted worker/candidate was continued or selected afterward.

There is NO native conflict/decision cap. Do not call this a repaired20k-conflict
baseline. Record native statistics if normally returned; after forced kill they
are UNAVAILABLE, not zero. This avoids relying on N31's unenforced conflict
request. A zero deadline is handled without launching a worker.

Accept SAT only after complete assignment/CNF and independent physical checks.
An unproved UNSAT is UNSAT_UNVERIFIED, never a model exclusion. Missing/malformed
output, nonzero exit or budget-policy defect is UNKNOWN/INVALID_RUNTIME, not
UNSAT. Preserve actual failures; no post-evaluation solver/budget repair.

## Mandatory runtime and tiny gates before full key searches

SHA256 namespace N50|2026102850|role|i|H, first four bytes big-endian/31bit mask.

1.Runtime-only zero-deadline case: no worker/native call. CPU-spin worker at
  deadlines1and7seconds must be killed/reaped and remain UNKNOWN. These are
  explicit runtime fixtures, not puzzle data.
2.Native Minisat22 PHP20-to19pigeonhole at deadlines1and7seconds, no proof/hint;
  require at least one real native timeout, entered marker and clean forced
  termination. If it unexpectedly finishes, retain its actual result; do not
  enlarge/retry PHP. If neither times out, the native-termination gate fails.
3.One7second worker batch of64six-variable Boolean CNFs: Random(seed('boolean',i)),
  12clauses each; each clause samples three DISTINCT variable indices1..6 and
  independent uniform signs. Compare every SAT/model or UNSAT flag with all64
  truth assignments. Require normal exit0; proof-disabled shutdown must not
  silently repeat N31's historical runtime crash. No cipher solve yet.
4.64degree5raw corpora from Random(seed('tiny',0)), same N49recipe: first32
  random initial deck/random reserve R/two active ranks/3x12uniform input panels;
  last32arbitrary no-double panels. Independently exhaust ALL H/F/A physical
  existence (N49 equivalence) and compare joint CNF SAT/UNSAT/model. One worker
  per case,7second deadline, no hint. Every SAT key must replay the full tiny
  data; tiny timeout/invalid return or oracle disagreement fails admission.
5.For all tiny true/returned keys check dummy embedding/removal, joint clause
  hashes, P/C/threshold/Z witnesses, all H conditional observations and exact
  source scopes. Include duplicate top, active dummy, nonfixed dummy, invalid
  reserve permutation, counter, missing conditional occurrence and physical-
  replay negatives. No new symmetry restriction may be added after evaluation.

## New full-sized recovery plants and immutable gate

Eight plants, Random(seed('plant',i)): sample initial83deck; sample a random
reserve permutation R fixing0. Enumerate its reserve cycles by increasing
smallest position, following R. Choose one active position uniformly from EACH
cycle, then sample additional distinct reserve positions to total26. If there
are more than26cycles, preserve UNKNOWN_UNAVAILABLE_PLANT; no replacement.
Uniform selector inputs at canonical nine lengths. This construction exposes
every base orbit to an active selector; unlike N49's supplied-key checks, full
key recovery cannot rely on unconstrained wholly inactive cycles.

Generate all keys/check serialized initial-selector pair and actual R/F/A key
hashes against prior experiments and one another BEFORE fits. No resampling.
Check every true joint assignment/CNF and physical key separately; never feed
truth to the worker. Require each plant's prefix to cover all83labels; missing
coverage is retained UNKNOWN_COVERAGE, no new seed.

For all eight, the original one-solve120second method must return a checked SAT
key with EXACT true H and normalized F/A, zero prefix errors and at least90%
frozen suffix selector membership. Compare reserve F/A after removing the dummy,
not the arbitrary original physical initial ordering. Any wrong/ambiguous key,
timeout, unavailable input or failed gate means ZERO Noita/control fits. Do not
promote a merely compatible key or true-key oracle branch to a recovery pass.
Truth/suffix is diagnostic only after the returned key is frozen.

These are structural recovery gates, not language/character accuracy. Uniform
synthetic inputs are not proposed Noita plaintext. Prior exposure is explicit:
all target values and preceding model failures were already known.

## Noita/control evaluation only if ALL gates pass

Sole analysis corpus data/corpus.json, all1036canonical cells, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Zero-based/header-inclusive/half-open. Each firstfloor(2*n/3)prefix,688cells,
fits; freeze one returned key BEFORE348suffix cells. No suffix repair/refit,
new H choice, larger cap, header omission, source phrase or letter-map fit.

Apply SAME joint all-H one-solve120second policy to Noita and unchanged16N44raw
controls, retaining original seeds and context/labeled split histogram/copy/
equality/no-double bindings. Freeze/control suffix evaluation identically.
Report full selector sequence, active support and frozen suffix membership,
not meaningless letters or decoded English. A target SAT key is mechanical
compatibility, not historical identification; UNSAT_UNVERIFIED excludes nothing.
Control ranks are descriptive, not discovery p-values or independent replication.

Max25full solves (8new plants+17target/controls),3000requested worker seconds,
plus fixed runtime/tiny gates and logged startup/verification/termination work.
If any admission gate fails, all full later stages are skipped explicitly.

## Independent audit and overall goal boundary

Checker imports no worker/producer/CNFbuilder. Independently rebuild joint
conditional encoding from raw inverse-token streams, validate every returned
full Boolean/physical key, dummy relation, key/split/control/source hash,
budget/return/timeout marker and original skip/admission decision. No native
UNSAT answer becomes a proof by checking only its requested settings.

Pin Python/PySAT/solver binary provenance, raw/full/prefix/CNF/key/code/protocol/
control/worker-result hashes and actual native statistics where available.
Keep original outcomes and failures. Append scoped ledger/reviewed ledger-only
manifest hash; run python -B verify.py. Complete meaningful nine-panel text and
independently distinguishing historical solution evidence remain required.
