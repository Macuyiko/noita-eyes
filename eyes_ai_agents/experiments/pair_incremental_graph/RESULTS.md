# N687: persistent SAT fixes coverage but regresses on base inference

The unchanged exposed N686 source686000 returned UNKNOWN after601.062
seconds:23 native calls,22 rejected graphs, no recovered pair chart. The
fresh687000 control was generated before fitting but stayed unrun, and the
Eyes fit stayed unrun. Neither a mechanism exclusion nor a key/plaintext
claim follows. This is a paired engineering test, not fresh blind evidence.

The revision addresses N686's two measured limitations: one persistent
CryptoMiniSat5.18.0 object with16 native threads retains all added clauses,
and round-robin claw separation distributes its128-clause budget across
labels. It also changes Gram inference: small negative supports are compiled
into all forbidden PSD patterns rather than one weighted inequality. These
are multiple changes, not an isolated causal benchmark of one component.

## What improved and what did not

All83 labels received claw constraints, rather than99.92% of N686's raw
cuts concentrating at0 or1. There were2816 new claw clauses and309 negative
Gram supports, producing29006 new pattern clauses. For297 five-label
supports the catalogue excludes all100 non-PSD five-vertex graph patterns;
the12 larger supports (six of size6 and six of size7) exclude their observed
impossible pattern only. That larger-support clause is a weaker consequence
than the whole prior weighted inequality; no contrary equivalence is claimed.
Actual acceptance still requires the same complete chart/action replay.

The initial logical graph model is the same as N686, but its SAT threshold
encoding expands2372 primary graph/inclusion variables into222714 Boolean
variables, including220341 BDD auxiliaries and a true constant. The base
has450286 clauses; the final model482108. No new variables were added by
geometry cuts. These auxiliaries do not enlarge the cipher hypothesis
space; they change its solver representation.

The first native degree-graph solve took113.489 seconds, versus0.114 seconds
for N686's first CP-SAT call on the SAME source before geometry cuts. This
combined solver/representation change clearly regresses on the base query.
Base construction took0.786 seconds, cut encoding0.957 seconds, and native
calls599.285 seconds. Native call time includes any internal preprocessing
and search; the Python API exposes no separate phase/branch counters, so
none are invented. One persistent object is verified, not a claim that it
performs zero internal setup. The last call used the remaining1.496 seconds
and returned UNKNOWN. Neither iteration nor size limits stopped the run.

N686 produced416 rejected graphs in600.108 seconds. Graph counts alone are
not equivalent measures of inferred geometry: N687 changes cut strength and
selection as well as engine/encoding. Neither method recovered a complete
chart. The initial-query timing comparison is unaffected by geometry-cut
differences because those cuts had not yet been added.

## Exact validation

Independent standard-library audit: PASS in2.599 seconds. It checks1099
graphs on up to five vertices against ALL principal-minor determinants,
independently of the producer's integer Schur-complement test;100 size-five
patterns are non-PSD. It verifies16 threshold cases under2040 complete
guarded/signed/duplicate-literal assignments and the incremental API check.
The8 exposed tiny full-map fixtures agree with5760 independently enumerated
chart assignments, including four non-affine-transposition negative decisions.

For the paired full-size source the audit independently reconstructs all
map-equivalent primary variable classes and base cardinality/degree
constraints, replays every recorded threshold DAG and emitted clause,
checks the exact cut patterns, retained prior constraints, CNF prefix hashes,
and gate. It extends the KNOWN source chart through all220341 canonical
BDD node values and verifies EVERY482108 final CNF clause. This is a
constructive soundness certificate: the true source remains allowed. It is
not blind recovery and was never supplied to the fitter. The final CNF
hash is67bf7ddedb7187cc7c69084829dcc81354b9bbf8f05915d15fb17934013d39a7.

The graph-catalogue cuts also allow unknown auxiliary membership. A true
shared-card graph satisfies2I+A=BB^T+2diag(auxiliary), which is PSD; thus
every principal2I+A pattern must be PSD. This supplies a general soundness
argument independent of the source-specific CNF extension. Gram vectors
only propose supports; exact integer checks prove their observed graph
patterns impossible. PSD survival itself is never accepted as a pair chart.

The source remains exactly the prior67-symbol-main-component/1365-auxiliary
choice fixture, compared with68/1573 for the actual four maps. There were
no source changes, topology repair, truth hints or actual fits. Defaults
were used for SAT seeds, with no override. Source exposure and changes in
inference preclude a fresh/blind or isolated causal performance claim.

The Boolean threshold representation should not be retried unchanged. The
balanced selection is independently verified, but solver persistence did
not compensate for this base encoding on the paired source. A useful next
step must retain efficient cardinality inference or change the identifying
information, rather than extend this configuration's time or seeds.

The sole actual analysis corpus remains data/corpus.json, all1036 symbols;
the paired and fresh inputs are explicitly synthetic relative-map fixtures.
Actual raw coordinates remain zero-based/header-inclusive/half-open, with
the four offsets1..L-1 unchanged. The actual fit was not admitted. No input
alphabet, auxiliary encoder, full cipher history, language, crib or untouched
prediction is recovered. Corpus/code/helper/source/chart/CNF/result hashes
are in result.json and the native-call checkpoint entries.

Commands:

```text
uv run --no-project --with pycryptosat==5.18.0 --with numpy==2.5.4 --with numba==0.68.1 python -B experiments/pair_incremental_graph/run.py preflight
uv run --no-project python -B experiments/pair_incremental_graph/preflight_audit.py
uv run --no-project --with pycryptosat==5.18.0 --with numpy==2.5.4 --with numba==0.68.1 python -B experiments/pair_incremental_graph/run.py search
uv run --no-project python -B experiments/pair_incremental_graph/audit.py
```

Result receipt SHA-256:
`3fef169e2ddeb977f6f768f765396be9958d406b34483e7d7b141850a22f5e70`.
Auditor SHA-256:
`1c8ebefc04cc1bedf8487f01845c70520e2ab593b9dac1dde338e066381613f0`.
