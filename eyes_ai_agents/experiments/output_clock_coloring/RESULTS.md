# Last-output complete-state clocks need at least seven states

**The observed adjacency graph has chromatic number exactly7**, both with all
symbols treated as ordinary and after excluding every panel's first symbol.
This gives an exact conditional exclusion of complete-state clocks with at
most6 states that universally prevent output doubles. No plaintext, key or
historical state count is identified.

## Model and proof of the bound

Assume a deterministic machine whose entire state after output c is h(c).
Also assume no legal input sequence can ever produce two adjacent identical
outputs. This universal avoidance is an additional model premise, not proved
by the observed absence of doubles.

If an observed transition c->d had h(c)=h(d), the input that emits d would be
legal in state h(d) and return to that same state. Applying it again would emit
d again. Thus every observed neighboring pair requires h(c)!=h(d).
The map h must properly color the undirected observed adjacency graph.

Six colors are impossible, so six such complete states are impossible. This
holds without any plaintext alignment, language, alphabet cap, common reset,
or locally injective readout assumption. It does not extend to machines with
additional hidden memory or input-grammar restrictions outside the stated
complete state, or machines that merely happen not to double on this sample.
Seven colors provide only an abstract state partition, not a compatible
fixed-alphabet cipher/readout table or a historical mechanism.

## Corpus graphs and exact decisions

Sole data/corpus.json, all1036 symbols loaded. Full graph uses1027 within-panel
transitions; body graph explicitly omits first cells, leaving1027 output cells
and1018 transitions. Cross-panel joins are excluded. All83 labels are vertices.

| Scope | Undirected edges | Clique witness | Checked chromatic number |
|---|---:|---:|---:|
|Full|790|5|7|
|Body-only|784|5|7|

A deterministic greedy coloring initially gives8 colors. One-hot SAT decisions
for5/6/7/8 colors then give UNSAT/UNSAT/SAT/SAT in both scopes. Independent
drat-trim checking certifies all four UNSAT proofs; direct inspection verifies
the seven- and eight-color assignments. Six-color UNSAT suffices to reject
all smaller state counts. The five-clique witness is valid but is not claimed
maximum; the lower bound7 comes from the proof, not that clique.

Each decision has a20-second budget, independent native processes, at most16
workers, no retries/hints. Every call finishes in under0.01seconds. The5-color
instances contradict by initial propagation (zero search decisions/conflicts);
the6-color calls report78/49 conflicts and106/80 decisions. No timeout or
presolve-only UNKNOWN is being presented as an exclusion.

## Encoding and independent validation

Each vertex has exactly one color; each edge forbids a shared color. A known
five-clique is normalized to colors0..4; other colors are ordered by first use.
These symmetry conditions preserve satisfiability: rename a coloring's clique
colors, then name the remaining colors by first appearance. The auditor verifies
the clique directly and independently regenerates every clause before checking
proofs/assignments. Complete graph edge occurrences are independently rebuilt
from the corpus, with the two actual cell indices retained per transition.
Those index pairs are positions, not half-open intervals.

Calibration includes119 tiny graph/k decisions checked by exhaustive coloring,
and known complete3/4/5-partite positive fixtures. The auditor independently
replays the119 exhaustive oracles. All actual coloring and input/key hashes,
CNFs, proofs and native statistics are retained. Producer and auditor exit0.

N770controls770000/770001 preserve directed bigrams and therefore yield exactly
the same full and body graphs. The audit checks this explicitly. These controls
are not independent replications or evidence of a target-specific statistical
signal. No ranking against controls or null probability is claimed.

## Consequence and limits

A three-state or five-state clock entirely determined by the preceding symbol
cannot explain universal no-double behavior here. A decoder with richer hidden
state is outside this argument. N785 concerned a broader deterministic machine
and established a four-state exclusion under different premises; the new
seven-state bound applies to this output-determined subclass only.

The useful next constraint, if this subclass is pursued, is whether a coloring
also permits a small fixed input alphabet and an actual readout/transition rule.
Graph coloring alone supplies neither. Do not interpret the found seven-color
assignments as a solved state machine or any plaintext decomposition.

All data were previously exposed. No blind split, ciphertext forecast or
statistical discovery is claimed. Coordinates are zero-based/header-inclusive;
all stated intervals are half-open. Corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Exact input/program/coloring hashes are in result.json/audit.json.

Audit retained results:
`uv.exe run --no-project python -B experiments/output_clock_coloring/check.py`.
Producer run.py uses python-sat1.9.dev22; reruns intentionally overwrite artifacts.
