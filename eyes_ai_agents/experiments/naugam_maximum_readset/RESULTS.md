# Arbitrary41-position no-double read sets normalize to a contiguous window

N864 is a model-conditional structural result, not an actual cipher fit.
For83-card fixed-distance swap+rotation with arbitrary fixed read setR:

1. Universal no-doubles holds iff R and R+(D+S) are disjoint.
2. If |R|=41, its gaps in the nonzero(D+S)-cycle are forty2s and one3.
3. An affine reindexing of DECK POSITIONS maps R to0..40 and transforms D/S
   while preserving every card identity, output, full update and inverse input.
   With reflection, transformed D+S=41. At most83 offset pairs represent the
   whole arbitrary41-position universally-no-double family before screening.

Thus N500's retained74 canonical maximum-window classes per framing cover
more than the originally contiguous-read recipe. They represent arbitrary
maximum-sized fixed read sets as well. This does NOT mean the four tested
N858/N861/N862/N863 cases exhaust them:72 classes/framing remain untested.
N500 survivors are necessary-condition survivors, not keys or compatibility.

The hypothesis UNIVERSAL no-doubles is not established by observing zero
adjacent equal ciphertext cells. Nor is an input alphabet of41 established.
Smaller alphabets require care: an explicit37-position independent set with
nine circular gaps3 and twenty-eight gaps2 is maximal and cannot extend to41.
So the normalization is not permission to replace arbitrary37-input models
by K41 tests. THEOREM.md gives the complete gap/conjugacy argument and limit.

Validation, not statistical sampling:

- Producer enumerates maximum independent subsets at n3/5/7/11/13:334 sets
  across every nonzero step, exact equality to the gap formula.19318 full
  one-step swaps/rotations across all distances/allowed heads commute with
  normalization.
- All6806 full83 step/start frames constructed,54448 deterministic physical
  updates with shuffled known roots give identical full states and emitted
  words after position transport. No output-label renaming.
- Independent checker enumerates bitmasks and circular gap starts, then uses
  card-LOCATION updates rather than deck-array swaps for every tiny move and
  every full83 step. Known source heads decode uniquely before/after transport.
- Explicit invalid read-set example emits an adjacent double. Explicit37
  counterexample is independent/maximal and not contained in any41 maximum
  set. Both producer and independent oracle check these facts.

Producer0.320s, independent audit PASS. No solver, longer budget, actual fit,
language, plaintext/key recovery, null/p-value or new provenance hunt. All1036
sole actual corpus symbols loaded/hash checked, not replaced by synthetic
fixtures. Coordinates remain raw0-based/header-inclusive/half-open. Detailed
code/root/source/output/CNF-census hashes in result.json/audit.json and the
referenced N863scope_census.json. The large83 completeness claim rests on
the mathematical gap argument, not brute-force enumeration of2^83 subsets.

The next meaningful finite search can cover normalized maximum-set settings;
these calculations alone do not solve the puzzle or certify native UNSAT.

```text
uv.exe run --no-project python -B experiments/naugam_maximum_readset/run.py
uv.exe run --no-project python -B experiments/naugam_maximum_readset/check.py
```
