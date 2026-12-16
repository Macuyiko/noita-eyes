# N680: full F9 line dependencies reject 342 of 2520 structures

The stronger intrinsic fixed-line test rejects 342 arrangements and leaves
2178 unexcluded under the conditional common-chart AGL(2,9)-on-81 plus two
separate extras model and four corrected trimmed equal-input/read-head words.
All 2520 candidates completed, with zero UNKNOWN/unstarted cases, in 2.494
seconds after compilation. Every rejected case derives the impossible
equality of distinct grid symbols **53 and 68**. No key or full affine
embedding has been obtained, and the model itself is not excluded.

Normalize two of the eight fixed-line labels to field coordinates 0 and 1.
The remaining six labels occupy six of the other seven F9 positions: 5040
assignments. Global field conjugation x->x^3 pairs equivalent assignments,
leaving 2520 exhaustive intrinsic line structures. Each supplies the entire
six-dimensional F9 kernel of its constant/coordinate matrix. Closing these
dependencies under the four observed partial maps and their inverses gives
rank 18 at each of the 2178 noncolliding fixed points; rejected cases stop
at rank 17 when the first forced equality appears. These ranks describe
necessary relation spaces, not actual coordinate embeddings.

The 840 F3 plane structures of N679 each have three F9 line structures:

| Rejected F9 structures in a plane | Number of F3 planes |
|---|---:|
| 0 of 3 | 582 |
| 1 of 3 | 216 |
| 2 of 3 | 0 |
| 3 of 3 | 42 |

All twelve N679-rejected planes are among the 42 fully rejected here. Thus
the stronger condition excludes 30 additional F3 plane structures, as well
as individual field structures within 216 other planes. These are finite
candidate counts, not probabilities or confidence in the affine mechanism.

The independent auditor uses twice as many F3 columns, representing real
and imaginary coordinates, and bitset elimination of forbidden columns.
The producer instead uses native F9 coefficient-nullspace intersections.
The auditor independently reconstructs the raw maps, enumerates all 5040
placements and 2520 conjugate pairs, solves the initial kernels as expanded
F3 systems, and recomputes every full least closure. Final spaces, histories,
and complete-symbol collision checks agree. It also checks 24 tiny systems
(12 against explicit full-vector F9 oracles), an incompatible S8 action,
and eight exposed N674 affine coordinate fixtures, including their map
invertibility and coordinate annihilation. Final independent audit: PASS,
32.301 seconds. These controls check soundness, not blind cipher-key recovery.

Full data/corpus.json remains the sole 1036-symbol input. Raw coordinates
are zero-based, header-inclusive, half-open; the four explicitly trimmed
windows are frozen in N679 run.py and independently reconstructed here.
The corpus and windows were already inspected. There is no untouched
prediction, language/crib fit, statistical null, or plaintext inference.
The result does not apply to arbitrary GAK/XGAK, semilinear actions, or the
broader AGL(4,3) model. More runtime on this saturated closure adds no cases.
Further progress requires an additional identifying constraint or an actual
joint embedding method, not treating the surviving structures as keys.

Commands:

```text
uv run --no-project --with numba==0.68.1 --with numpy==2.5.4 python -B experiments/affine_line_dependencies/run.py preflight
uv run --no-project --with numba==0.68.1 --with numpy==2.5.4 python -B experiments/affine_line_dependencies/run.py target
uv run --no-project python -B experiments/affine_line_dependencies/audit.py
```

Exact input/code/helper/fixture/parameter/result hashes are in result.json
and audit.json. No recovered key exists to hash. Result receipt SHA-256:
`a4899ee474ec6d51b0460a2aa55217124ec9615396e5366d8bde6041aff9a462`.
Auditor SHA-256:
`1a381c997bc1224986a1f4c9c7a95540528724d12f66ba102a7be906909d79e7`.
