# N679: 12 fixed-plane structures rejected, 828 unexcluded

Under the conditional common-chart AGL(2,9)-on-81 plus two separate extras
model and four corrected trimmed equal-input/read-head hypotheses, all 840
intrinsic F3 plane structures on the eight known fixed labels were tested.
Twelve force different symbols 53 and 68 to have identical coordinates.
The other 828 reach a noncolliding dependency-space fixed point. No timeout
or unstarted case occurred; target time was 0.560 seconds after JIT warmup.
This is weak discrimination, not a cipher witness or family exclusion.

The eight labels are 13,19,21,42,44,47,49,70 in the invariant 68-symbol
component, which cannot contain either extra. A nonidentity F9 affine map
with these eight fixed points must fix an F9 line of nine points. That line
is a two-dimensional affine plane over F3. Fixing the first two positions
to (0,0),(1,0) leaves 5040 normalized placements; quotienting their sixfold
stabilizer yields exactly 840 distinct five-dimensional dependence spaces.
Every candidate uses all five seed dependencies and all domain-supported
linear combinations, transported through all four partial maps and inverses.
Final relation ranks range from 8 through 14 on the 68-symbol component.

An independent standard-library Python auditor deduplicated all 5040 kernels
directly, then recomputed every complete closure using bitset arithmetic and
direct elimination of forbidden coordinates. The producer instead uses
Numba integer arrays and a coefficient-nullspace intersection. All bases,
rank histories, terminal states and first collisions agree. Twenty-four
tiny full-vector-space oracles, one incompatible permutation action, and
eight exposed N674 known-coordinate F9 fixtures pass. The latter check
soundness and exact coordinate annihilation, not blind cipher-key recovery.

All 1036 source symbols remain in data/corpus.json; only the explicitly
specified trimmed windows generate the necessary maps. Coordinates remain
zero-based, header-inclusive, half-open. The data and hypotheses were already
inspected; no untouched prediction or statistical confidence is claimed.
This result does not transfer to the broader AGL(4,3) fixed-hyperplane model.
The 828 remaining cases have no supplied full embedding, key or plaintext.

The result suggests testing the full F9 line dependencies next: affine F9
maps preserve more relations than the F3 plane used here. That is an intrinsic
constraint of this same model, not permission for arbitrary seed/field sweeps.

Commands:

```text
uv run --no-project --with numba==0.68.1 --with numpy==2.5.4 python -B experiments/affine_axis_dependencies/run.py preflight
uv run --no-project --with numba==0.68.1 --with numpy==2.5.4 python -B experiments/affine_axis_dependencies/run.py target
uv run --no-project python -B experiments/affine_axis_dependencies/audit.py
```

Exact corpus/code/helper/fixture/parameter/result hashes are in result.json.
Result receipt SHA-256:
`723d4a51291f73159d82cf6536346092b94f379971768906bc4e22cb14d9919a`.
Auditor SHA-256:
`7c3f1b0fbf5ec8fb3ccdaceb11b6d6f02ab232c504ae65234bba449d28babdb9`.
