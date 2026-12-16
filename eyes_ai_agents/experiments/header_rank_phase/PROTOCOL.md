# N179: factored exact SAT for unknown-rank header phases

Frozen before CNF/native fitting. Model hypothesis: first raw h is a state field;
for body fullpos t+1, p=q(c)-q(h)-t mod83, one arbitrary shared permutation q,
q(0)=0 gauge, one shared support S of at most37 values, zero allowed. No language,
plaintext equality or distinct-letter interpretation is assumed. Every nonzero
common clock step is coordinate-equivalent after scaling q and S; step0 is
outside. This is NOT N168 numeric-affine-header phase: q(h) is unknown and coupled
to body ranks. It is narrower than independent panel phases, still unexcluded.

Question: can a compact SAT formulation decide this model and return independently
checked prefix witnesses or a checkable UNSAT proof? Finding compatibility does
not recover historical q, plaintext, language or meaning. UNKNOWN remains open.

Encoding: Q[c,r] is a one-hot rank bijection; Boolean U[s] marks support with
sum<=37. For each panel m define B[m,z]=U[z-q(h_m)]. Conditioned on Q[h_m,r],
link each B[m,z] bidirectionally to U[z-r]. Every body occurrence t,c requires
Q[c,r]=>B[m,r-t]. Own sequential counters enforce atmost1/37. This factors
about4.7million direct ternary clauses into about200thousand clauses. Prove
equivalence, never infer UNSAT from a wrong or unverified encoding.

Sole data/corpus.json all1036 retained, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Fit original full[1:floor(2*n/3))679, suffix348 unused by worker. Body b=fullpos-1,
clock t=b; zero-based/header-inclusive/half-open otherwise. First field is retained
and used as q(h); state not reset at cut. All actual values previously exposed.

Pin python-sat1.9.dev17, Glucose3 with proof logging, default phases/ordering,
no true-key/old-key hint or supplied support. One call per case,90sec interrupt
at solve entry,105sec parent safety beyond request. No conflict/restart/solver
retuning or extra calls. Interrupted/timeout UNKNOWN. Native UNSAT is
UNSAT_UNVERIFIED until independent RUP verification succeeds. Allow at most
200000 proof lines/64MiB and300sec independent verifier per proof; outside cap
UNKNOWN_PROOF, never exclusion. Proof deletions may be conservatively ignored
because all previously admitted RUP clauses are entailed. Any non-RUP addition
is unsupported, not a repair or accepted RAT proof.
An initial-CNF unit-propagation contradiction is itself an independently checked
empty consequence even if Glucose logs no proof lines; this distinction was
specified after a generic unit-conflict tooling smoke check, before any fixture
or actual CNF search.

Runtime clarification BEFORE any source/actual fit: logical preflight printed
its artifact but process exit1 was reproduced by a standalone explicit-interrupt
probe reaching normal main end AND Python atexit. Cause remains unknown; original
failure is preserved. A nonzero child exit is ALWAYS UNKNOWN_NONZERO_EXIT, never
SAT/UNSAT, even if an UNKNOWN_INTERRUPT artifact exists. Independent logical
preflight validation is separate from the failed original invocation. No solver,
seed, model, gate or solve budget changes. Parent105sec safety is measured from
spawn (conservative about short CNF construction time), then kill and reap.

Implementation resolution BEFORE source/actual fits: persistent-venv probes
show normal Glucose3 solve() SAT/UNSAT/proof/no-solve exit0 with the EXACT SAME
native binary a71abb7099171f9a77d70e4e66b495719cb6ef33b23b9b740e4cf648c8063249.
solve_limited(expect_interrupt=True) exits1 even on trivial SAT without an actual
interrupt; interrupted probes also exit1 after atexit. Cause not established.
Preserve original worker/preflight/probes. Use normal solve() in child processes,
no internal interrupt call (undefined with normal solve). Parent enforces90sec
from logged SOLVE_ENTER monotonic time,105sec from spawn hard safety, kills/reaps
on limit. Poll granularity .05sec; preserve actual times. Nonzero/kill UNKNOWN,
no result conversion to success. Solver/native/model/cap/decision gate unchanged;
no source/actual trial had begun. New plain-call preflight separately validates
logical tests and a native PHP external termination/reap; it is not a pass of
the original failed invocation. Three ephemeral-launcher direct probes failed
BEFORE Python because uv's reported temp path had disappeared; do not count
those as native tests. Persistent experiment-local venv fixes that path issue.

Preflight: tiny n3/4/5 structural fixtures against exhaustive anchored q and
support-union oracles; own counter extension checks; generic SAT/UNSAT and
interrupt/reap smoke checks. Full known-key fixture must satisfy every CNF clause
under explicitly constructed auxiliary variables before actual searches.

Fresh decision positives:2 independent arbitrary rank/support sources K26/37,
seeds179001/179002, q sampled then subtract q0, S uniform K-subset, per-panel h
uniform and codes independent uniform from S, physical circle emit at rank
p+q(h)+t. No coverage/duplicate/opening conditioning. Global conjugates seeds
179101/179102. True support/ranks not worker inputs. BOTH pair outputs freeze
before comparison. Gate all four return SAT and verified valid prefix witnesses;
no exact-source-key/letter recovery requirement. Freeze then evaluate suffix
membership diagnostically. First pair UNKNOWN/failure stops second+actual;
second pair failure stops actual. Native false UNSAT on a planted source is
an implementation failure, not evidence against the model.

If gate passes: actual, one global relabeling seed179501, and N174 fixed joint0/1
matched controls. No replacements. Same90sec CNF/solver effort; global is an
invariance control, not independent statistical negative. Matched preserve local
headers, both-split raw histograms, literal N15 contexts and equality/history;
do not claim fitted-rank code counts preserved. Fourfits maximum here, fourcal,
eighttotal/720requested solve-seconds. No target inference from lower control
completion speed. No language ranks/pvalues; native UNSAT without audited proof
not an exclusion. Prefix SAT with failing suffix is a failed frozen witness,
not a family exclusion or an invitation to refit on that suffix.

Independent check reconstructs CNF semantics/hashes, verifies SAT assignment,
permutation/support/physical circle replay and all frozen suffix codes. Any
UNSAT claim requires full independent RUP trace check ending empty. Three damaged
artifacts must fail checks. Hash input/key/CNF/native binary/code/proof and
original budget/gates. No old executable dependency, network cipher/code fetch,
language model or external contact. Official PySAT docs consulted only as tooling
references. Ledger entry after results and baseline verify before claims.
