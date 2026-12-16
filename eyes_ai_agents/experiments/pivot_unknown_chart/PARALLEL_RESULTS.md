# Sixteen-worker comparison: recovery remains unresolved

The user-directed16-worker trial returns UNKNOWN with no chart. Native
time is614.143 seconds and observed total time615.225 seconds against the
requested600-wall-second cap. The native time limit was not an external
hard process deadline; the overshoot is reported rather than counted as
an exact600-second run. No recovery gate passes and no actual Eyes fit
is admitted. The original one-worker trial remains unchanged.

The two runs use identical source650000, training rows, encoder, n13/u5,
input cap37, seed650 and128 projected-key ceiling. Only worker configuration
changes to preferred num_workers=16. The parallel wrapper also records a
model digest. Its40123-variable/100567-constraint model matches the frozen
encoder/input binding. The source is already exposed, so this is a same-
instance configuration comparison, not fresh blind evidence.

| Trial | Requested workers | Native seconds | Returned charts | Status |
|---|---:|---:|---:|---|
|Original|1|599.705|0|UNKNOWN|
|User-directed portfolio|16|614.143|0|UNKNOWN|

Raw parallel response counters are1656013 branches and136880 conflicts.
They are logged, not interpreted as comparable total portfolio work or a
speedup ratio. Both time-limited trials remain unresolved; neither supports
a general performance ranking or a cipher-family exclusion.

The machine reports24 logical processors and127.46GB RAM, with75.81GB
free at initial inspection. Process snapshots show sustained multi-core
CPU use (e.g.6730.5 CPU seconds after469.3 elapsed seconds), and about10GB
resident memory. These are sampled resource observations, not peak-memory
measurements. Large CP-SAT recovery defaults are now16 workers in the
workspace protocol; small oracle checks and explicit benchmarks can remain
single-worker. Historical run files and their worker counts are preserved.

Official pinned parameters describe multi-thread search as a portfolio of
different strategies and prefer num_workers over num_search_workers:
https://raw.githubusercontent.com/google/or-tools/v9.15/ortools/sat/sat_parameters.proto

## Supplied-key diagnostic

After both blind trials finish, a fresh model pins all83 chart variables
to the stored canonical physical source key. This16-worker diagnostic
returns OPTIMAL in0.829 seconds with zero branches/conflicts. It confirms
that the large encoding admits that known solution. The complete key was
provided; this is not recovery, a replacement blind key or repaired gate.
Its worker count supersedes the original unexecuted one-worker diagnostic
plan following the user's instruction, as recorded before execution.

The independent audit verifies source regeneration, the identical frozen
encoder/train hashes, parameter counts, empty-key/freeze/gate semantics,
and every supplied key pin. It imports the independent physical decoder,
not the producer. Its first execution hit a Windows path-separator lookup
KeyError; normalizing hash-key paths corrected the checker only. Neither
trial/model/input was changed or rerun for that correction.

No actual mechanism, plaintext, language or key is established. The cap37
and shared reset remain hypotheses. Failure to infer an arbitrary pair
chart with these formulations is not evidence against that cipher family.

Commands:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/pivot_unknown_chart/parallel_run.py
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/pivot_unknown_chart/pin_check.py
uv.exe run --no-project python -B experiments/pivot_unknown_chart/parallel_audit.py
```

Exact encoder/source/plan/parameter/dependency hashes are recorded in
parallel_result.json and pin_check.json. Parallel receipt SHA256:
03ebdbc81378e4f9094e50ec196ce488fa48d434688d42d2a21b0f5b778f6a48.
Independent audit SHA256:
de0dfde8f36e50bd3e5e7534eade8cc56e12ab7b6a43783c652672436753064f.
