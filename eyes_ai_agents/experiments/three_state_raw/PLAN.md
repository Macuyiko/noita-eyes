# Three-state raw-data reversible transducer

Model: a common-reset deterministic cipher with H=3 states and K<=37
input symbols. Each input permutes the three states; each state's input
readout is injective into the 83 ciphertext symbols. All 1036 canonical
symbols, including position 0, are ordinary output. No plaintext, language,
passage equality, crib, perfect-isomorphism assumption or special header.
Three is the elementary state-count lower bound ceil(83/37).

Exact feasibility reduction: for each observed (entry state,ciphertext)
there is one exit state. These used edges form a bipartite multigraph of
entry/exit states with both degree bounds <=37. Proper bipartite edge
coloring assigns <=37 input symbols, each a partial state permutation;
complete each to a permutation, filling unused readouts injectively.
Conversely every physical key induces such a graph. Fit this reduced
automaton directly; no input-color names need be searched.

Falsifier: exact infeasibility excludes only this H3/K37/common-reset/
ordinary-first model. Native INFEASIBLE is recorded as uncertified native
search, not a proof-certified or general finite-state exclusion. UNKNOWN
means no conclusion. A SAT automaton is only compatibility; constructing
and replaying a complete reversible key is required before reporting SAT
physical compatibility. No alphabet language or mechanism identification.

Budget: exactly three CP-SAT cases, each120 wall seconds,16 workers,
seed762; log search progress, presolve time, branches/conflicts. No
restarts, hints, larger H/K or retuning. Cases: planted physical3-state/
37-input key with full83 coverage; actual; N759 admitted control0 seed759000.
The control preserves panel histograms/bigrams/first4/last, repeated4grams,
protected literal paths and an E4/W4 anchor. Its full input/hash is frozen.
Same fitting budget and statistic: SAT/INFEASIBLE/UNKNOWN. One control is
descriptive, not a significance test or independent replication.

Recovery check: known physical plant generated before fitting, hidden
key, request any compatible completed key, not the original key. No
prediction or source-key-identification claim. All target data exposed;
full-corpus feasibility, no holdout. Small fixtures and fixed physical
truth validate reduction mechanics, not blind large-key recoverability.
Independent replay uses inverse state permutations and all complete key
tables if SAT. Exact input/code/key hashes and zero-based/header-inclusive/
half-open coordinates retained. No old workspace dependency. This is a
new no-word-ties minimal-state scope versus N511/N512, not a larger retry
of their failed five-state tied-key recovery.
