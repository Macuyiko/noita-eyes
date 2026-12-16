# Root-integral flow fails its first29-card recovery gate

N848: UNKNOWN/time limit, no physical key, no reserve prediction, no actual
Eyes fit. The first fresh29-card source is separately known physically
valid. Failure is computational, not a cipher or parameter exclusion.

Same coupled head/passive-partner formulation as N846/N847; only841 root
occupancy cells binary, all later states/flows continuous. Parameters
p29/D12/rightS2/K14; source848000, three116-cell input panels, fit87 each
(261 training), reserve87 total. Both848000/848001 were generated once
before fitting; source1 unknown fit remains UNRUN by the frozen stop rule.
No PT equalities, source-key hints, warm starts or language model.

The original model has322654 variables,238351 equalities and102312 partner
inequalities. HiGHS1.8.0 via SciPy1.16.3 reduces it by about15s to117803 rows,
133233 columns (578 binary,30 implied integer,132625 continuous),1243660
nonzeros. It starts the root MIP/analytic-centre/LP phase. At the limit it
reports23445 LP iterations,0 completed branch nodes and no incumbent.
This is not a presolve-only timeout; no claim of completed branch search.

Native result: Time limit reached,120.481s including wrapper; external
121.930s, clean exit0. The180s process guard is unused. Native soft120s
overrun is disclosed. threads16 and parallel=True are accepted with no
prior string-option fallback; the forwarding warning is retained. Requested
threads do not establish16 simultaneous branch workers. No CPU speedup or
general solver ranking is claimed.

Independent audit checks all322654 known-source primal variables against
the occupancy/flow interpreter, exact source/input generation and reserve
data, sanitized training-only request, accepted option type, hashes and
terminal records. The known source vector has zero residual; this is not
unknown-key recovery. No unknown solver vector/key was returned.

The13-card recovery result remains valid, but did not scale to this gate.
No83-card run follows. A separately frozen redundant-integrality version
could test whether retaining implied later-state integrality improves
propagation; it would be a new representation, not an extended successful
version of this failed run.

All1036 actual corpus cells were loaded/hash-checked but not fit. Synthetic
fixtures are explicit, never a substitute analysis corpus. Raw coordinates
zero-based/header-inclusive/half-open; benchmark train/reserve lengths are
explicit above. All source/model design was exposed before evaluation;
seeds848000/1 were newly frozen without resampling. No blind historical
forecast or plaintext/key claim.

```text
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_flow29/run.py
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_flow29/check.py
```

Full model/source/log/code hashes in result.json/audit.json. Actual corpus
SHA256:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
