# N24 — sparse-increment structural recovery: eight UNKNOWN outcomes

**No structural key recovered. All eight full-sized synthetic runs return
UNKNOWN without an incumbent q. Every true planted key independently satisfies
the constraints. These are bounded solver non-recoveries—not cipher/language
exclusions, zero-accuracy decodes, or INFEASIBLE results.**

No increment-to-character translation, Noita or matched-control fitting was
authorized or performed. The full puzzle remains unsolved.

## Frozen family and new method

This narrower classical autokey subfamily uses one fixed, distinct nonzero
increment per plaintext character:

```text
q(c_i) = q(c_(i-1)) + s(plaintext_i) mod83
```

q is an arbitrary permutation of83labels; s maps the named alphabet injectively
into1..82. Each panel resets previous raw label to0, including its first
symbol. At most Ldistinct differences occur for an Lcharacter alphabet.
This is a support-cardinality bound, not N22's small-movement bound. It is not
N23's82-homophone family, a retuned tempering ladder, or a revision of that
failed recovery result. The classical source is not developer authentication.

The constraint model uses allDifferent q, q(0)=0, positive modular edge
differences, shared used-increment bits with sum<=L, and redundant outgoing/
incoming difference allDifferent constraints. It minimizes declared increment
support. One frozen spectral hint comes from the smoothed prefix transition
matrix's largest-magnitude positive-imaginary eigenmode; it is not a hard
constraint or a compatible-key witness.

OR-Tools9.15.6755 CP-SAT runs with one worker, one seed, and both120wall-second
and30deterministic-time limits. No restarts, alternative eigenvectors, larger
budgets, changed masks or alternative models were tried after evaluation.

Only the first floor(2*n/3)cells per panel,688total, enter the graph and hint.
All348suffix cells are reserved for a frozen support check IF a key is found.
All target data were previously exposed, but none were fitted in this run.
All1,036canonical symbols remain loaded unchanged from `data/corpus.json`.
Coordinates are zero-based, header-inclusive, half-open.

## Full-size outcomes

Two fixed1,036character passages per mode use offsets1,500/7,500 in the
resources' reserved70–80%bands. All source lengths were preflighted. All eight
deterministic plants visit all83raw labels, including all83in the training
edge endpoints; there are no missing-prefix-label or unavailable-input cases.
No plant/key was replaced or resampled. The known keys were validated before
each fit and independently regenerated afterward, never supplied to search.

| Mode | Plant | True prefix support | Cap L | Solver status | Wall seconds |
|---|---:|---:|---:|---|---:|
| English + space | 0 | 24 | 27 | UNKNOWN | 34.91 |
| English + space | 1 | 24 | 27 | UNKNOWN | 37.32 |
| English letters | 0 | 23 | 26 | UNKNOWN | 39.68 |
| English letters | 1 | 24 | 26 | UNKNOWN | 40.49 |
| Finnish + space | 0 | 21 | 30 | UNKNOWN | 37.68 |
| Finnish + space | 1 | 20 | 30 | UNKNOWN | 35.86 |
| Finnish letters | 0 | 20 | 29 | UNKNOWN | 36.66 |
| Finnish letters | 1 | 20 | 29 | UNKNOWN | 39.20 |

Each run exhausted approximately30deterministic-time units before the wall
limit, with1.05–1.10million recorded branches. Solver lower bounds remained0;
no incumbent/objective value or q was returned. Deterministic time is a solver
work measure, not elapsed seconds; slight check-granularity overshoot is retained.

Consequently qaccuracy, exact recovery and frozen suffix-support accuracy are
**unavailable**, not0%. There is no fitted support minimum to compare with the
known true support. No full-size infeasibility or identifiability conclusion
can be inferred. Structural gates remain unpassed in every mode, so the
conditional translation stage was correctly not attempted.

## Verification and limits of verification

- All64tiny cases are checked against every24permutation q with q(0)=0 on a
  five-symbol wheel. The39optimal and25infeasible outcomes agree with a separate
  exhaustive oracle. Positive planted and self-loop negative cases are included.
- Pre-fit tests independently replay all eight full plaintext/key/raw streams
  using physical cyclic wheels, and verify reset, inverse, source length and
  affine-gauge mechanics. Language modes may share underlying source words;
  these are not independent source replications.
- The independent checker imports neither CP-SAT nor the fitting code. It
  regenerates all resources/plants/keys, verifies their hashes and known
  constraint witnesses, reconstructs only-prefix graph counts, checks spectral
  eigenvector residuals/phase ranks and selected eigenvalue magnitude, and
  verifies every admission/status decision and prefix-label diagnostic.
- Model-proto text hashes, solver/version/configuration, bounds, conflicts,
  branches and timing statistics are recorded. The audit does not independently
  replay the full CP-SAT search or certify a full-sized optimum/UNSAT proof.
  None was claimed. A reported full-size INFEASIBLE would have contradicted a
  known witness and been treated as a defect, not a cipher exclusion.

All available checks pass. No global/per-panel null fit is made, because
recovery admission failed. Global raw renamings fixing reset0 are mathematical
invariances of this unknown-alphabet class, not informative statistical nulls.

## Reproduce and evidence

```text
uv run --no-project --with ortools==9.15.6755 python -B experiments/sparse_autokey/test_engine.py
uv run --no-project --with ortools==9.15.6755 python -B experiments/sparse_autokey/run.py
uv run --no-project --with numpy python -B experiments/sparse_autokey/check.py
uv run --no-project python -B verify.py
```

- Original results SHA-256:
  `95c6e2fb28c347d45e91e0439ecee8a1b9392fc38d5c436373d3cb20d5140ded`.
- Independent audit SHA-256:
  `8204e55f84eb64554032581c5a0f4c85f9f8c697551dd9b13ea805b861a10ceb`.

Original reports remain unchanged. Input/source/protocol/code/model/planted-key
hashes and exact coordinates are retained. No mechanism/key, meaningful full-
corpus plaintext or independently distinguishing solution replay was recovered.
Tiny solver correctness and baseline verification cannot replace those objective
requirements, nor does this bounded failure establish an overall research blocker.
