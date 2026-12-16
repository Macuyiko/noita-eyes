# N31 — incomplete capability gate, with a conflict-budget defect

**All8full-sized known-compatible plants return UNKNOWN without a candidate
q/K. No Noita or control fit was admitted.** The requested20,000-conflict cap
was not enforced as intended: recorded counts are439,937–742,043per solve.
The approximately120second wall interrupt ended every fit. These are NOT
results of a clean protocol-conforming20,000-conflict search.

The original report and solver statistics are preserved unchanged. This
capability non-recovery/budget defect excludes no cipher family or language,
does not negate the known planted witnesses, and is not an overall goal blocker.
N30's UNKNOWNatcap30and conditional L>=29bound remain unchanged.

## Unchanged model and exact encoding

N31tests global consistency of N30's surviving bounded family:

```text
(q(c_panel[i]) + K[i])mod83 in[0:30)
```

q is ANY shared permutation of0..82; K[i] is ANYshared synchronous phase.
All first symbols are included, panels align at0, and the active plaintext
window is contiguous. No header exception, crib, realignment, panel-specific
key/phase, noncontiguous support or language model is introduced.

The one-hot CNF has exactly-one Q[c,x]per label and wheel position and one
T[i,k]per shared phase. For each training cell c at i and possible qposition x:

```text
not Q[c,x] OR (OR T[i,(p-x)mod83] for p=0..29)
```

Sequential exactly-one auxiliaries, q(0)=0rotation gauge and q(1)in1..41
reflection gauge are checked against independent reconstruction and true
synthetic assignments. Reflection q->-q/K->29-Kpreserves the window. Each
full-sized model has35,516variables and120,328clauses. Known true keys satisfy
the exact CNF before fitting and independently afterward; they are never
supplied as solver hints.

One frozen training-only spectral hint uses co-column pair counts, smoothing
0.01, symmetric degree normalization, second/third-largest eigenvectors and
phase-angle ranks, followed by gauge normalization. Clock hints maximize
training support, ties lowest phase. The independent checker verifies the
matrix hashes, eigenvalue ordering/residuals, rank construction and phase
selection. No alternate eigenvectors, source keys, seeds or suffix choices
were tried after evaluation.

## Data, split and actual outcomes

The sole analysis corpus remains ALL1,036cells in `data/corpus.json`, SHA-256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Coordinates are zero-based, header-inclusive, half-open. Fit each panel's first
floor(2*n/3)cells,688total. The348suffix cells remain outside fitting.
All target data were previously exposed; any split is retrospective, not blind.

Eight fixed fresh plants use random shared q, random plaintext positions0..29,
and a nonconstant shared Kwith jumps30..53, guaranteeing no raw doubles.
All8visit all83raw labels. No key/text/seed was replaced. Gauge-normalized
true assignments satisfy every prefix constraint. No structural exclusion is
possible for these known-SATinputs.

| Plant | Solver result | Recorded conflicts | Requested conflict cap | Wall seconds |
|---:|---|---:|---:|---:|
| 0 | UNKNOWN | 742,043 | 20,000 | 120.683 |
| 1 | UNKNOWN | 559,058 | 20,000 | 120.037 |
| 2 | UNKNOWN | 439,937 | 20,000 | 120.025 |
| 3 | UNKNOWN | 474,074 | 20,000 | 120.030 |
| 4 | UNKNOWN | 492,167 | 20,000 | 120.043 |
| 5 | UNKNOWN | 499,447 | 20,000 | 120.001 |
| 6 | UNKNOWN | 489,752 | 20,000 | 120.199 |
| 7 | UNKNOWN | 482,540 | 20,000 | 120.047 |

Each uses python-sat1.9.dev17/Glucose3with the same hint/search settings and
one solver call. Native internal restarts are in the recorded statistics;
there were no extra externally selected restart seeds. The wall timer is a
safety interrupt, not a hard real-time guarantee; its observed overshoot is
retained. The conflict-cap overrun is a genuine protocol defect, not renamed
as an allowed tolerance. Its exact native cause has not been established here.

No q/Kincumbent, exact-key diagnostic, frozen target text or suffix-membership
result exists. Those metrics are UNAVAILABLE, not0%. The predeclared gate
requires all8plants to return SATwitnesses, so Noita/control/language fitting
was correctly skipped. The planned131suffix cells with trained phases and
217UNIDENTIFIED_Kcells were not evaluated because no frozen fitted key exists.

## Pre-fit runtime failure and repair

Native proof-enabled PySATprints logically successful tiny tests but then
fails during Windows shutdown with status0xC0000409(3221226505). The preserved
standalone diagnostic uses64identical six-variable Boolean contradictions,
not cipher inputs. Native proof-enabled execution fails; the same batch with
native proof logging disabled exits0. Glucose4/CaDiCaL/CPython3.12diagnostics
did not resolve it. WSLwas installed but only stoppeddocker-desktopregistered;
Docker's Linux daemon and a compiler were unavailable. No OS setup was changed.

BEFOREfull-sized fits, the protocol documented disabling only unsafe native
proof logging. The cipher CNF, Glucose3,20,000-conflict request,120second solve
limit and spectral preference were unchanged. For any UNSATanswer a separate
pure-Python DPLL/naive-UPproducer gets20,000nodes/120seconds to produce DRUP
clauses; the independent watched-literal checker must verify every addition
and a final empty clause. Incomplete/failed proof generation is UNVERIFIED,
never excluded. The earlier crashed pre-fit runs were not relabeled passed.

After this repair, all pre-fit checks passed WITHnormal process exit:

- 64tiny n5cases:38SATwitnesses and26independently checked UNSATproofs agree
  with exhaustive circular q/phase compatibility, including N30's triangle.
- 32n5/n7cycle plants recover the exact normalized qand frozen relative
  coordinate differences. These are designed small recovery tests, not proof
  of generic83symbol recovery.
- 64Boolean CNFtruth-table tests and64deliberately invalid/missing-final-empty
  proof negatives pass the separate checker.

No full-sized UNSATresult occurred, so no full-sized certificate producer or
proof verifier was invoked. The native shutdown repair succeeded operationally;
it did NOTrepair or validate the later conflict-limit enforcement.

## Audits and their limits

The original independent checker imports no solver/runner/CNFbuilder. It
reconstructs the encoding, validates spectral hints, regenerates all plants,
verifies gauge-normalized true assignments against the actual CNF and physical
wheels, rechecks all tiny proofs/oracles/cycle recovery and retains all8UNKNOWNs.
That audit passes. It checks the REQUESTEDbudget fields but does not prove
the native solver respected them.

A separate POST-evaluation `budget_audit.py` compares actual recorded conflict
counts with the requested cap and marks all8noncompliant. It imports no solver,
does not refit anything, and leaves the pinned runner/checker/report untouched.
Its result is `INCOMPLETE_CAPABILITY_AND_CONFLICT_BUDGET_DEFECT`. This distinction
prevents a green semantic audit from being mistaken for budget compliance.

No global-renaming control fits occurred because admission failed. Their
prospective invariance status is not a statistical result. No Noita source,
plaintext alignment or language was inferred from either audit.

## Evidence and commands

```text
uv run --no-project --with python-sat==1.9.dev17 --with numpy python -B experiments/keystream_sat/runtime_check.py
uv run --no-project --with python-sat==1.9.dev17 --with numpy python -B experiments/keystream_sat/test_engine.py
uv run --no-project --with python-sat==1.9.dev17 --with numpy python -B experiments/keystream_sat/run.py
uv run --no-project --with numpy python -B experiments/keystream_sat/check.py
uv run --no-project python -B experiments/keystream_sat/budget_audit.py
uv run --no-project python -B verify.py
```

The runtime/run/budget-audit writers refuse to overwrite their original files.
Do not rerun this experiment with repaired limits and overwrite its outcome.

- Original results SHA-256:
  `56d94e1b66c02d00271ee23096cee335fc29977e3c90b89e195566f7ad93f7fa`.
- Independent semantic audit SHA-256:
  `b93874695ba648c2d680fc088cdce792e4bb0b51bc249f0eb4ec8aa35196cbcd`.
- Post-evaluation budget audit SHA-256:
  `b4927d7d970954760c63500cc4b2f2f500fcdb8adc0ebba57e2d65d3acfcb664`.

Exact corpus/code/protocol/CNF/plant-key hashes, solver versions, hints,
statistics and runtime diagnostic hash are retained in the original report.
All1,036analysis cells remain intact; the old workspace is not a dependency.

After the reviewed ledgerN31addition and ledger-only manifest hash update,
`verify.py` passes14tests/24pinned files/45scoped ledger entries. This verifies
baseline integrity, NOT budget compliance, decryption or historical authorship.

## Actual solving objective

| Required deliverable | Actual evidence |
|---|---|
| Complete evidenced mechanism/key and all9decoded panels | No fitted full-size structural key, let alone historical key or meaningful decode. NOT ACHIEVED. |
| Independently supported complete meaning | No Noita plaintext fitted or identified. NOT ACHIEVED. |
| Independent solution replay/distinguishing frozen predictions | Small proof/witness audits pass, but full capability is incomplete and conflict budget defective. No solution validation. NOT ACHIEVED. |

The full goal remains active. Any future reopening needs an explicitly new
record, verified budget enforcement and a justified recovery/encoding method;
these UNKNOWNs must not become exclusions or a successful solver baseline.
