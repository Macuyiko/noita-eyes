# N354: direct pattern placement does not recover the fresh source keys

Both fresh known-answer source cases end UNKNOWN at the candidate-pattern-test
cap, without a prefix key. Both matched controls also end UNKNOWN. Therefore
the frozen recovery gate fails; no actual Eyes fit, suffix selection, character
translation or source/cycle-type sweep was performed. This is a failed inference
method at its stated budget, not an exclusion of the arbitrary-reserve model.

| Case | Supplied cycle lengths | Entered states | Pattern tests | Seconds | Stop |
|---|---|---:|---:|---:|---|
| source0 | 1,1,14,31,35 | 26831 | 100000000 | 22.257 | test cap |
| control0 | 1,1,14,31,35 | 19675 | 81742462 | 30.005 | soft time |
| source1 | 2,6,17,57 | 25668 | 100000000 | 24.106 | test cap |
| control1 | 2,6,17,57 | 21038 | 100000000 | 23.199 | test cap |

All four searches ran sequentially once and exited normally. Total search time
was99.567seconds. The 30-second condition is soft, checked at search boundaries;
no exact hard deadline is claimed. The state cap100000 was not reached. No
parameters, sources, gates or budgets changed after outcomes; no retry occurred.

The model is the existing N188common83reset/IVswap/non-top emit-swap-THEN-fixed
arbitrary-reserve-permutation/global-support<=30 hypothesis. True initial top
and true cycle lengths were supplied, as in N213; ordering and support were
unknown. Thus even a successful diagnostic would not have been a full Eyes
decoder. The new method places each token directly into a cycle position,
grows the required support union, checks all remaining domains and a full slot
matching, and uses empty-cycle rotational/interchange symmetry only for branching.
Applying that branch restriction to Hall domains would be unsound and was
explicitly avoided. This differs from prior alternating optimization and CNF.

Across four searches,79860matching checks produced68404Hall rejections. These
counts show that the necessary test pruned visited branches; they do not show
effective key recovery, completeness of the root search, or a performance gain
over earlier solvers. All93140fully closed subtrees were retained and independently
checked. The72entered but unclosed states at interruption remain unresolved;
no missing branch is called excluded.

Before full searches,48tiny cases were compared against complete permutation
enumeration:33positive/15negative, all agreed. Zero-state and zero-pattern-test
caps correctly returned UNKNOWN. Two corrupted positive/negative certificates
were rejected. The final independent checker regenerated every tiny count,
checked every closed branch/Hall certificate and every result/job/code binding,
and replayed all2054known-source body cells with inverse positions. PASS.
Known-key physical replay is not unknown-key recovery. No suffix accuracy or
support-membership prediction exists here because no prefix key was returned.

Fresh keys/selectors used seeds354001/354002, without coverage conditioning or
replacement. Controls354201/354202 separately shuffle prefix/suffix fixed-token
streams and invert ownership. They preserve IV and split token counts, not all
raw motif/context structure. One control per source is diagnostic, not a null
distribution or statistical evidence about the Eyes. The actual sole corpus
remains all1036cells; only its nine lengths/hash supplied these fixture shapes.

Coordinates: raw zero-based, header-inclusive, half-open. Fit raw
[1:floor(2*n/3)) totals679cells; reserved raw[floor(2*n/3):n) totals348.
Body time t=raw_position-1. The supplied cycle coordinates are model slots,
not ciphertext coordinates. The actual corpus is fully preexposed.

Inputs SHA256:
e3ce992c1d0b24e02d4f3f8bb18229b5549115f34b99156abdb1f5a363a67dd7.
Exact supplied keys, input/code/plan/job hashes, budgets and physical fixtures
are retained in inputs.json and per-job artifacts. check.json records result
hashes, audit-code hashes and all completion/limit counts.

This route is parked: no more unchanged placement budgets, starts or cycle-type
variants are justified by branch-pruning counts alone. No historical key,
plaintext, language, mechanism or solution has been recovered.

Commands:

    uv run --no-project python -X utf8 -B experiments/cycle_pattern_placement/prepare.py
    uv run --no-project python -X utf8 -B experiments/cycle_pattern_placement/worker.py source0
    uv run --no-project python -X utf8 -B experiments/cycle_pattern_placement/worker.py control0
    uv run --no-project python -X utf8 -B experiments/cycle_pattern_placement/worker.py source1
    uv run --no-project python -X utf8 -B experiments/cycle_pattern_placement/worker.py control1
    uv run --no-project python -X utf8 -B experiments/cycle_pattern_placement/check.py
    uv run --no-project python -X utf8 -B verify.py
