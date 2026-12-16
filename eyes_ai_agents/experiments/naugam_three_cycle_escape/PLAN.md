# One three-card escape from the six exposed N807 traps

Freeze p83,D33,S8,K41, common reset, raw0 external, no PT ties/language.
All1036 target cells loaded; explicitly synthetic N807 sources use817 prefix
reads and210 reserve. The six positive-score endpoints, original source keys,
full topology and reserve results were exposed. This is a targeted diagnostic,
not independent confirmation or an actual Eyes optimization.

At each saved single-swap local minimum enumerate all2*C(83,3)=183762
three-card initial-key cycles. For a<b<c, orientation0 sends old(c,a,b) to
slots(a,b,c); orientation1 sends old(b,c,a). Enumeration order: lexicographic
triples, then orientation0/1. Choose first minimum forbidden-training-head
count. Record complete score histogram and number of strict improvements.
If strictly better, apply exactly one such cycle, then run N807's unchanged
strict single-swap descent until zero or a new certified single-swap local
minimum. No second cycle, restart, plateau step or changed score.

Falsifier: a full scan with no improving cycle means three-card cycles alone
cannot directly descend out of that particular trap. An improving witness
shows the single-swap neighbourhood was restrictive, not that global recovery
works. Exact source-key/source-head recovery and frozen210-cell prediction
are required before claiming a recovered planted key. If random-start traps
remain unrecovered, no actual/control fit follows from this experiment.

Apply the identical scan/selection/descent to all six endpoints (two near-key,
four originally random starts). Those are start-information controls, not
ciphertext null controls or independent cipher replications. Whole run budget
180 wall seconds checked between batches4096/steps; unfinished scans must be
labelled budget-limited, not exhaustive. No cherry-picking or retuning.

Independent audit: literal rotating-deck replay of every selected cycle/path,
source-head/reserve checks, complete3403-neighbour check at every new positive
endpoint, candidate enumeration completeness via independent ordered tuples
and exhaustive small-card cycle/score oracles, plus frozen preselection batch
samples checked by literal physics. Retain exact source/input/key/code/result
hashes and raw zero-based/header-inclusive/half-open coordinates. Register
outcome and verify baseline. Hash-pinned N806 evaluator is reused explicitly.
