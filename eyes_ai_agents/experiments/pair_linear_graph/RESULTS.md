# N686: linear geometry recovery fails; selection/setup limitations identified

Fresh source686000 returned UNKNOWN after600.108 seconds. The solver
produced416 candidate graphs, each rejected, then timed out on solve417.
It added53248 claw inequalities and5809 integer Gram inequalities, with
no additional model variables. No complete source pair chart was recovered.
The prospective gate therefore left the actual Eyes fit unrun. No mechanism,
key, plaintext, prediction or model exclusion follows.

This was prospective graph inference using the new N685 constraints, not
another annealing attempt. Unknown inclusion/degree and partial-map adjacency
equivalences give2289 relation variables plus83 inclusion bits:2372 model
variables throughout. Each candidate receives up to128 new compressed claw
inequalities and16 disjoint-support Gram certificates; acceptance requires
complete star reconstruction and actual13-card permutation lifts for all
four partial maps. There were no full-size graph no-goods. The512-candidate
cap was not reached. Native total branches23,965,283; conflicts24,866.

The fresh source has a67-symbol main component and1365 auxiliary choices,
compared with68 and1573 in the Eyes. Primary domains26/29/27 match the
actual extracted counts. The generator/seed686000 was frozen without topology
repair, resampling or truth hints. Its three-cycle stutter is a calibration
recipe only; the fitted model permits arbitrary relative card permutations.
This is a relative-map fixture, not a full cipher plant.

## Independent audit

PASS in8.531 seconds. It independently enumerates5760 tiny chart assignments
across four positive and four single-eye-transposition negative fixtures;
the latter's native decisions agree with their complete finite oracles.
Positive production oracles may stop at a found witness;720 is their chart
space, not a claim that each positive production loop visited every chart.
The independent audit does visit all720 charts per fixture.

The audit regenerates the full-size source, verifies every graph's exact
degree/inclusion/map invariance, all previously added constraints on every
later returned graph, all integer Gram violations and disjoint supports,
all claw patterns, and every cut on the known true source chart. Every Gram
cut has a nonnegative source sum-of-squares certificate. The true source
chart remains allowed throughout; it was never supplied to the fitter.
Logs, worker counts, branches/conflicts, phase starts, hash integrity and
the failed gate/absence of an actual fit are also checked. Numerical eigenvalues
alone are never used to exclude a graph.

## Post-evaluation diagnostics

Two important limitations were found without changing the frozen run:

* Raw claw centers:0 accounts for43164 cuts,1 for10041, and2 for43.
  Thus53205 of53248 cuts (99.92%) are centered on just0 or1. The frozen
  lexicographic128-cut quota repeatedly visits the first eligible centers.
  Relation compression transports further implications, so this does not
  mean other graph variables are wholly unconstrained, nor prove the bias
  caused failure. It does expose poor direct coverage of global geometry.
* Summed time before search starts is411.66 seconds across417 calls, out
  of538.523 native seconds and600.108 total seconds. This includes presolve,
  initialization and preloading; it is not a pure presolve measurement.
  Restarting the solver after each batch repeats that work. Every call logs
  a search start, ranging0.07..2.73 seconds, with2303 presolved variables.
  The last call reaches search at2.27 seconds of a2.273-second native budget
  and records zero branches. Earlier calls did substantial real search.

The first and last returned graphs still have38276 and38166 total induced
claws respectively, despite satisfying all earlier learned inequalities.
These counts describe generated control graphs, not ciphertext facts or
independent replications. The diagnostics are saved separately and were
not fed back into selection or treated as a successful recovery.

A useful revisit must address balanced/global separation coverage and/or
repeated solver setup. An unchanged longer run, new seed or larger count
of lexicographically selected cuts is not supported by this result. The
validity of N685's exact inequalities remains intact; their sparse cutting-
plane recovery implementation has not demonstrated practical capability.

All1036 previously inspected symbols remain loaded from data/corpus.json.
Raw positions are zero-based/header-inclusive/half-open; windows explicitly
use offsets1..L-1. Pair readout and repeated-input/read-head hypotheses
remain unestablished. No auxiliary encoder, input mapping or full cipher
history is recovered. Exact corpus/code/helper/source chart/model/log/result
hashes are in result.json/source.json and per-call trace entries.

Commands:

```text
uv run --no-project --with ortools==9.15.6755 --with numpy==2.5.4 --with numba==0.68.1 python -B experiments/pair_linear_graph/run.py
uv run --no-project python -B experiments/pair_linear_graph/audit.py
uv run --no-project python -B experiments/pair_linear_graph/diagnostics.py
```

Result receipt SHA-256:
`184b158c4011c9ade2cf0439bea904053c49f3e60506136fa336e1f2d2e120da`.
Auditor SHA-256:
`757cdb48ebabaeee71dcbe4c3a1368d18928cbc6d0bd5554d92029f9264e2c0d`.
