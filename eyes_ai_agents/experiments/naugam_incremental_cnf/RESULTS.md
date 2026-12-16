# N672: persistent parallel CNF refinement fails source recovery

UNKNOWN at600.283 seconds, seven native calls, six returned candidates,
zero physical keys. Source reserve gate failed; no actual Eyes search admitted.
No cipher exclusion, recovered message, language or key is claimed.

Same83card D33/S8/K41 common arbitrary reset, raw0 external, retained t=raw t+1,
three primary trimmed input-word hypotheses with untied entries. Full1036 raw
corpus loaded. Training global0,1,2,6,7,8:667 retained cells; reserve3,4,5:360.
Fresh source672000 direct fixed random/greedy head-class coloring on the full
exposed target prefix topology, including reserve. All83 eyes overall/in training,
41 training heads. No optimizer/resampling/coverage repair. Structural conditioning
and retrospective reserve, not pristine historical holdout.

One pycryptosat5.18.0 CryptoMiniSat object,16 threads, default solver options/no
seed override, persists across refinements. One-hot integer positions/sequential
AMO, initial-card injectivity, monotonic domain/binary-relation clauses and exact
touch/partner swap clauses. Protect previously declared integers during subsequent
binary projection, so earlier clauses remain valid. Same earliest16 failing whole
trie-edge rule, first candidate each call, no hints,64 iteration cap,600 nominal
total seconds including setup/encoding and native calls. Native branch/conflict/
presolve statistics unavailable through this API; no internal phase claim.

| Master | Retained positions | Cumulative clauses | Encoding (s) | Native solve (s) |
|---|---:|---:|---:|---:|
|0|168|89,133|0.844|0.136|
|1|1420|935,686|2.375|2.401|
|2|2700|1,787,215|1.781|1.908|
|3|3786|2,523,474|1.563|3.839|
|4|4672|3,118,973|1.357|46.953|
|5|5506|3,681,418|1.264|198.698|
|6|6338|4,242,135|1.544|335.300 (UNKNOWN)|

The first six candidates all fail literal physical training replay.96 whole
trie edges were enforced before the last call. Final model1,050,118 Booleans;
cumulative clause file98,541,495 bytes. Fixed-source physical predictions were
never available, hence no alignment or reserve inspection for selection.
Posthoc candidate training prefixes progress from all1 to[30,30,34,30,30,32].
These are invalid training fits, not recovered inputs or predictive evidence.

The operating-system resource sample records8206.19 CPU-seconds over535.64
elapsed seconds, about15.3 cores on average, with9.45GB working set. It confirms
parallel activity. The observed short encoding costs do not prove internal
learned-clause retention/scaling or a causal speedup over N671: sources differ.
Native search time now dominates measured Python encoding time. The control
remains unsuccessful; another unchanged budget/seed retry is not justified.

Independent standard-library audit:100 anchored binary CSPs versus19044 complete
assignments;12 exact swap truth tables including aliases,492 assignments/59 valid,
checked against saved CNF with independent DPLL;12 cipher fixtures enumerate30960
keys and preserve all15 valid keys. Full source regeneration/physics/topology,
all six original master assignments/root injectivity/candidate keys/failing-edge
selection,23424 cumulative known-key cut checks, cumulative clause prefix hashes
and line counts, and gate checks PASS. Native incremental SAT->SAT->UNSAT and
short timeout API checks pass. This verifies records/encoding checks, not recovery.

Initial preflight stopped on a wrapper error: pycryptosat rejects an explicit
assumptions=None, requiring the argument to be omitted. Corrected before source
generation/search; all preflights rerun. `run_v1.py`/`abort_v1.json` preserve the
attempt; no source/target verdict was produced by that implementation.

SHA256:

- Corpus:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
- Full source:f0b82fec9928ad0f40981bdb552eaeafc44d1da6206e82aff5d3c3c6abc35199
- Source heads:d1b2c0aba1007485162ea4b17228ff08e83b6a68355e51f02a4bf6ee9bb9d4cf
- Source key:762c3132b6928f69298a889516f081671cd424a592b310b44ee67af045286ba6
- Receipt:11f6878701e88394f16fe9efe873b9e69af4f4590f5d05d3ad452df81cd566b4
- Audit code:5d2dbed4320f0cd54ea051ea78808f8ccd763931d0a24afc328c897820197be2
- Resource sample:90c86d93615607a21be91440f8ecb7979cc53d1ede79480eb3be6eb5862bed47

Receipt pins all input/helper/producer/plan/source/control/preflight/trace/
checkpoint/clause files and the preserved preflight correction. Audit additionally
pins its independent builder/resource sample. Reproduce without native packages:

```text
uv run --no-project python -B experiments/naugam_incremental_cnf/audit.py
```
