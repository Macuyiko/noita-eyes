# Fixed-partner origin basins give2416 cross-time constraints

N878 strengthens the unexecuted N877 asynchronous lead. Compatible order of
shared labels is NOT required. If each individual CT prefix has no internal
repeat, and the two distinct target labels occur in NEITHER prior prefix,
then their stationary input positions differ:

```text
h_left[t] - t*S != h_right[u] - u*S  (mod n)
```

Common root/emit-at-head/swap h,h+D/rightS Naugam is assumed. There is no
alphabet-size/window/no-double/equal-PT-word premise. A same-update full-domain
first nonce qualifies. This does not establish the historic mechanism or
identify input letters, a key or plaintext. See THEOREM.md for the proof.

The key argument: without repeated emissions within a prefix, every active
stationary head lies at an initial slot of some emitted label. Cards not
emitted in EITHER prefix can move only backwards through those slots along
the fixed partner function. Different unseen origins have disjoint basins.
This uses the stationary directed graph, related to N469's origin reasoning
and N805's rotation-free inverse, without their equality policies/clock model.
It is a new inference, not a new inverse recipe or key-space reduction claim.

The full1036 sole corpus yields2416 symbolic inequalities:187 at equal times
(including ALL131 N876 bounds),2229 across different times.123 involve
shared-prefix labels in opposite orders, showing why the earlier merge-order
restriction would discard valid bounds. These counts are coordinate relations,
not independent statistical observations or compatible-key counts. Rotation
S remains symbolic; a fixed S gives the corresponding forbidden head offset.

Producer exhausts n3/4/5, ALL D/S, all ordered internally distinct prefixes
through length n-2 (including empty), all distinct target labels outside the
union:133016 target inequalities, including36384 shared-order inversions.
Literal rotating-deck checks and independent stationary-position/origin-basin
membership checks agree. General83 validity rests on the proof and card-label
renaming of the common root, not exhaustive83-card permutations or masks.
Sixteen deterministic global label renames preserve all actual coordinates;
they are invariance controls, not independent null replications/p-values.

Three explicit controls isolate the boundaries:

- An internally repeated prefix permits two fresh targets at the same
  stationary head (the N876 no-double-preserving counterexample).
- Locally fresh but union-old targets can coincide, despite unique prefixes
  and universal no-doubles. Freshness must include the OTHER panel's history.
- A noncommuting arbitrary partner/shared-shuffle example also coincides,
  despite unique prefixes and union-fresh targets. The broad N876 f/P theorem
  does not justify removing clocks when conjugated partners vary with time.

All examples retain common roots; no observed adjacent CT doubles. Details,
input words and exact parameters are frozen in result.json/PLAN.md.

No native key fit or large solver run. All actual data exposed. Full1036
corpus loaded/hashchecked; analysis explicitly concerns stated distinct
prefixes and target pairs, not a truncated fixture. Raw0-based/header-inclusive/
half-open. No actual family exclusion, key, named PT/language or solution.
Exact input/code/control/result hashes in result/audit JSON. Corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

```text
uv.exe run --no-project python -B experiments/asynchronous_fresh_origins/check.py
```
