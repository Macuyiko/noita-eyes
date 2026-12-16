# Sparse round tables and prediction

Use the canonical digit order and five independent rotating
round tables from N594. A table entry of zero leaves the
updated digit unchanged. Minimize the count of nonzero
entries among the 125 possible entries. Use the first 22
aligned cells for fitting and the seven new pairs from
the last 12 cells for evaluation. Fit the same model to
the target and the same 16 fixed global relabel controls.
All target positions were already exposed.

Use an incremental cardinality bound with at most eight
solver calls and 20000 conflicts per call. Initialize with
the saved N594 prefix key, then bisect the bound. Keep
SAT upper bounds and certified UNSAT lower bounds. Stop
at UNKNOWN and keep the best witness, without treating it
as optimal. Freeze the witness before reserve evaluation.
Use the same budget and objective for each dataset.

A known sparse eight-entry plant is built with the same
repeat pattern and train/evaluation sizes. Replay its
known key and the blind fit. Check a deliberately
impossible zero-budget transition. Independently replay
every selected table and verify the nonzero count.
No language mapping or new cipher assumptions.

## Descending from a replayed key

The first bisection did not improve the target key. A fresh
run instead starts at one fewer nonzero entry than the
current witness. Use that witness as a branching phase
hint. One bounded call at each improved upper bound,
up to eight calls at 20000 conflicts each. Stop if the
next bound is infeasible or unknown. Keep the initial
bisection receipt as a separate diagnostic. Same data,
key starts and reserve score for all target and controls.
