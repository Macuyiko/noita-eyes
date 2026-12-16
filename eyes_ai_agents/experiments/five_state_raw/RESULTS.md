# Five-state raw key inference fails its recovery gate

**UNRESOLVED. No target/control fit was attempted and no five-state exclusion
or actual compatibility key is supplied.** Two known-valid full five-state
machines could not be recovered within the registered budgets.

The model has5states, exactly37inputs, one reversible state permutation per
input, locally injective readout, common reset0 and universal no-adjacent-repeat.
All1036target symbols would be ordinary outputs. No word ties/cribs/language.
It is not automatically a perfectly isomorphic cipher family. N785's<=4state
bound motivates testing5, without claiming5is sufficient or historically true.

## Preserved coverage failure and declared repair

The original iid fixture on source0seed786000 missed label24; source1seed786001
covered all83. Its planned native stage was therefore **UNRUN**, as prescribed
in PLAN.md. run.py and inputs.json remain unchanged. This was a fixture coverage
failure before any native model construction, not solver or cipher evidence.

COVERED_PLAN.md separately declares the repair before native inference. Use
the exact same frozen keys and original iid inputs. On each key, take a
deterministic shortest state walk to unseen output labels, then keep the
original inputs at their original positions once coverage is complete. No key,
seed or sample was reselected. The artificial coverage prefix is not iid or
hardness-matched. Inference receives neither keys nor input hints.

|Source|Changed input cells|All83labels covered by raw end|
|---|---:|---|
|source0|82|E1[0:84)|
|source1|81|E1[0:83)|

Both full physical sources have185state/output incidences, universal no-repeat,
and full reversible37-input updates. The independent checker decodes/reverses
both original and covered versions and independently reconstructs the coverage
walk using reverse shortest distances. It checks all5*37*37adjacent input pairs.

## Native unknown-key recovery

|Case|Status|Seconds|Search starts|Branches|Conflicts|
|---|---|---:|---:|---:|---:|
|source0|UNKNOWN|120.262|0.79|962628|83|
|source1|UNKNOWN|120.296|0.88|2672711|120681|

Both used16workers,seed786,120s cap, no hints/restarts. Presolve ended promptly;
search ran. Reported branch/conflict counters are not portfolio-worker sums.
Neither case returned a key. The gate therefore left actual/control UNRUN.
The actual corpus/control were frozen in the inputs but not submitted to a
solver. Failure on known-valid sources prevents interpreting this inference
method's failure as evidence against the cipher model.

The exact regular entry/exit decoder reduction and edge-coloring constructor
are reused from the small hash-pinned current-worktree N785helper, with H=5.
No old-workspace code dependency. No original-key identification, plaintext,
language, holdout prediction, significance claim or target exclusion.

check.py imports neither producer nor OR-Tools. Input/code/helper hashes,
source keys and native models/logs are retained. audit.json passes; manifest.json
records exact canonical key hashes and artifact hashes. Coordinates are
zero-based/header-inclusive/half-open. Sole target data/corpus.json, all1036cells;
synthetic fixtures are separately named and never substituted for the corpus.

No unchanged longer run is justified here. N787 separately evaluates an explicit
redundant inference constraint on the same frozen fixtures; it does not change
these results or retroactively pass this recovery gate.
