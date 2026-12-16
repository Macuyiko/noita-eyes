# N824: Kissat solver substitution on frozen N673 physical CNF

Requested by user after discussion of symbolic initial decks. This is a
solver-change capability experiment, not a new cipher model or generic longer
retry of CryptoMiniSat. N673 full physical CNF is reused byte-for-byte:
experiments/naugam_eager_cnf/control.cnf clause payload, SHA256
fb91ae919f40cfdedb874e084c51aae7b226c5e039ac04e21ad37892eef943f0.
3124773 Booleans,12408575 clauses,285387701 bytes. The first task is to recover
a PHYSICAL key on this exposed planted source; an arbitrary SAT assignment is
not sufficient. No altered CNF, hints, key pins, learned clauses or source repair.

Exact model: Naugam83cards, emit deck[i], swap i/i+33 mod83, rotate right8,
i in0..40, one common arbitrary reset. Raw0 external; full actual corpus1036
loaded in original experiment,1027 retained. Original three trimmed word
hypotheses with untied entries (see N673 receipt). Source673000 generated using
full exposed target prefix/input-equality structure. Train original panels
0,1,2,6,7,8 (667 cells); reserve panels3,4,5 (360 cells). All data and this source
were previously exposed; this is not a blind benchmark or historical holdout.

Engine: official upstream Kissat, pin commit before build and record version,
archive and binary SHA256, Linux build in existing digest-pinned GAP container.
The current HEAD resolved before evaluation to
8af8e56f174b778aef3aa45af9f739b2a5f492c2.
Use default options/default seed, one native standalone call with --time=600
native alarm limit and externally enforced630 wall-second stop. Container limit:
one CPU and32GiB RAM. No restarts, seed portfolio,
options sweep or encoding changes. Original CryptoMiniSat used16threads and
600 nominal total seconds including encoding; standalone Kissat is sequential.
Therefore results are not a CPU-matched performance ranking. This directly
tests whether the different engine can recover this unchanged instance.

Preflight: official build tests and original12 tiny eager CNFs, checking all
returned SAT literals. The four projection-empty physical fixtures have only
partial satisfiable CNF files, not UNSAT encodings of the rejected physical
problem; do not compare their CNF status to their physical key count. Add a
separate two-unit contradiction and a satisfiable two-clause smoke formula.
Kissat --relaxed still requires a DIMACS header: a two-variable smoke formula
failed at parsing before any planted fit. Preserve setup_headerless_* receipts
and run_headerless.py. Before the actual call create separate copies consisting
of one correct DIMACS header followed by the EXACT frozen clause bytes. Verify
payload hashes and header counts independently. This is a parser adapter, with
no logical clause change. Pin
and record exact input/output hashes. An attempted PySAT kissat404 Windows
smoke call exited1 with no output; this is setup failure, not a CNF test.

Falsifier/gate: if SAT, independently validate the full Boolean assignment on
EVERY input clause, decode initial deck with frozen N673 schema/setup, physically
decode all667 training cells, freeze a training-only injective input-name
alignment, predict all360 reserve ciphertext cells from supplied source inputs.
Only a physical key and successful source predictions pass. First model only,
no reserve-based selection. If UNKNOWN/timeout, no exclusion or actual fit.
If UNSAT, treat as conflict with known source certificate requiring investigation,
not as a cipher exclusion. No actual Eyes search in this registered solver
substitution; a successful source gate would justify a separate next experiment.

Observe native parse/simplification/search statistics where available; do not
infer search or presolve solely from elapsed time. Retain complete solver log,
OS exit code, container status and exact wall/CPU limits. Runtime guard stops
only the uniquely named experiment container. No unrelated process termination.

Input provenance: data/corpus.json is sole actual analysis corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Raw coordinates zero-based/header-inclusive/half-open; N673 payload positions
are raw-1. All old experiment files remain immutable. Record concise ledger
entry and verify baseline after terminal result/audit.
