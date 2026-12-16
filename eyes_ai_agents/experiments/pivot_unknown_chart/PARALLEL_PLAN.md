# User-directed16-worker comparison

User challenged the untested single-worker default while the N650 trial
was running. Resource inventory reports24 logical CPUs,127.46GB RAM,
about75.81GB free. Use num_workers=16 for the next hard recovery trial.
Official pinned9.15 parameters describe parallel search as a portfolio:
https://raw.githubusercontent.com/google/or-tools/v9.15/ortools/sat/sat_parameters.proto

Preserve the original one-worker result. After it exits, use the identical
source650000, exact same training rows/model/n13/u5/cap37, seed650,
600 total wall seconds and128 projected chart keys. Change only workers
to16; no original chart/palette hints, parameter sweep or source reselection.
All source data and true key have already been exposed for evaluation;
this is a same-instance performance comparison, not fresh blind evidence.
Do not run the large trials concurrently or combine partial lists into a
claim of completeness. Parallel execution need not be deterministic.

Freeze each trial's projected keys before full-ciphertext support<=37 and
physical-validity filtering. Audit each positive key independently; no
UNKNOWN exclusion or repair of the one-worker gate. A comparison on this
one instance is not a universal speedup claim. No actual Eyes fit here.
Record worker/resources/source/model-input/code/parameter hashes and both
native statuses. Future paired actual/control searches must both use16.
