# N151: coupled conditional assignment recovery failed calibration

Both completed fits fail the frozen full-key recovery gate. The first fresh
original and its global-renaming conjugate used the same budget; remaining six
fits were not run. No actual Eyes fit occurred. This is a method failure, not
an exclusion of the progressive-wheel model.

| Case | Prefix violations /688 | Selected /true support size | Correct suffix codes /348 | Exact key |
|---|---:|---:|---:|---|
| Original |108|37/26|7|No|
| Renamed conjugate |107|37/26|6|No|

The model retains one arbitrary83symbol ordering, shared arbitrary support of
size<=37, per-panel offsets and fixed+1clock, with ordinary first symbols. This
method keeps those variables coupled in a single out-of-support-cell objective,
unlike N136's independent timing translations. Given support/offsets, the entire
ordering is solved as a minimum-cost assignment. Given ordering/support, each
panel offset is exhaustively optimized. Given ordering/offsets, the support is
the best fixed-size residue set. All support sizes1..37 received8restarts and
32sweeps. These are exact conditional optimizations, not a joint global solver.

Both selected candidates are conditional-block fixed points: their final input
support/offsets equal their final state, the ordering assignment has a verified
optimal dual, every panel offset is optimal conditional on the other variables,
and the final support has maximum retained counts at its size. Nevertheless,
the known planted26residue keys yield zero prefix violations and outrank both
selected candidates. Perfect conditional block solutions do not suffice for
joint recovery in these two cases. Adding iterations alone is not an evidenced
repair. This does not prove a global optimum, source-key uniqueness or that no
different coordinated method can recover the model.

Budgets completed normally in9.9333823/8.0262651fitting seconds, below the300s
safety bound. Total18944ordering assignments,151552phase blocks/12578816phase
candidates,18944support blocks. All592restart winners and592final-sweep ordering
assignments were audited. An independent scalar checker constructs exact dual
potentials and verifies3980608inequalities; it does not call SciPy's optimizer.
It independently regenerates all8sources,8288physicalwheel cells,5504prefix
membership cells, gauges/conjugacies,32tiny block oracles, all saved selection/
phase/support costs and frozen suffix decoding. Three damaged key/cost/input
artifacts are rejected. Not all intermediate native calls are replayed.

Only1/83and2/83ordering coordinates match source truth (including the forced
zero anchor); both have only the forced offset anchor correct. Prefix code
matches are4/688and19/688. Wide support membership is not code accuracy or
plaintext recovery. The conjugate preserves all raw structure and is not an
independent statistical negative or second independent source.

Sources used fresh151001..151004keys, no retries/coverage conditioning; the
fitter received only688prefixes/n/cap/fitseed/budgets, no source keys/support,
codes, plantseed or suffix. Its candidates were frozen before suffix evaluation.
No language, letter map, cribs, inherited pins or plaintext equalities were used.
N134/N135/N136results remain unchanged. Exact input/key/code hashes are in
sources.json, fit payloads and audit.json; runtime NumPy2.5.4/SciPy1.18.1.

Sole actual corpus remains data/corpus.json/full1036 SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Only its complete names/lengths/hash were used for calibration, never a fixture
substituted as actual data. Positions zero-based/header-inclusive/half-open;
prefix[0:floor(2*n/3)),suffix[cut:n). Actual data previously exposed.
No historical mechanism/key/language/meaning or solution is established.
