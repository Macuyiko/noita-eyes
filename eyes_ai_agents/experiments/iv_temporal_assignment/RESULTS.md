# N198: temporal assignment fails finite-source capability

The new estimator fails its mechanical source gate. No actual Eyes fit was
run. This does not exclude the arbitrary-reserve model or identify a language,
key, plaintext or historical mechanism.

The model is unchanged from N188: common83-card reset, first cell swaps as IV
without update, body emits/swaps a non-top selector then applies an arbitrary
82-position reserve permutation, at most30 active selectors. The new inference
estimates that permutation by one global assignment of adjacent-time token
cross-moments, separately for all83 possible initial tops. No supplied top,
language, crib, phase hints, cycle restriction or iterative refinement is used.

## Why the ideal estimator works

Write b_t(x)=1[G^t(x) in A]. For ideal membership rows define temporal columns
v_y=(b_0(y),...,b_(T-1)(y)). The cross-time matrix has
C[x,y]=dot(v_(G(x)),v_y). The true assignment G scores sum_y ||v_y||^2.
For any other permutation H its score deficit is exactly
one half of sum_x ||v_(G(x))-v_(H(x))||^2, hence nonnegative. Any maximum
assignment respects the ideal one-step membership recurrence, even when the
matrix is singular and the literal true G is not identifiable.

Uniform independent selectors give an unbiased empirical cross-moment up to
the common |A|^-2 factor. This source-model property is not an established
Noita property. Finite observations need not recover the ideal optimum.
Exhaustive ideal checks cover442 permutation/support cases at reserve sizes1..4;
the independent checker enumerates every candidate assignment and verifies
every maximum's recurrence. This is not finite-sample recovery evidence.

## Fresh finite-source results

| Dataset | Selected top | Required support | Fit seconds | Suffix membership |
|---|---:|---:|---:|---:|
| Source198001 | 68 | 80 | 0.564 | 337/348 |
| Related global198101 | 80 | 80 | 0.524 | 337/348 |
| Split-token shuffle198201 | 22 | 81 | 0.663 | 343/348 |
| Source198002 | 13 | 79 | 0.434 | 334/348 |
| Related global198102 | 12 | 78 | 0.407 | 340/348 |
| Split-token shuffle198202 | 75 | 80 | 0.550 | 347/348 |

All498 assignments finish, with no safety timeout or retry. Each result's
support is the exact union of G^t(x) required by its prefix observations, not
a recovered 30-selector witness. None of the four original/global views meets
the frozen support<=30 gate. The suffix was inspected only after selection;
large support and high suffix admission are not predictive character accuracy.

Post-fit supplied-true-head diagnostics find9/82 and8/82 correct successor
edges for the two original sources, respectively, with the same edge counts
in their related views. These partial matches do not meet the full mechanical
gate and were not used for candidate selection or a second fit.

Global renaming preserves optimal matrix scores for every transported head.
It need not transport the particular optimum chosen under ties: the second
source's selected support changes79 to78 in its related view. Neither number
is near30. No label-invariant key recovery or independent replication is
claimed. Shuffle controls preserve true-head per-panel split token counts and
IVs, but do not preserve pinned contexts/all-head counts; they are calibration
diagnostics, not statistical Noita controls.

## Verification and limits

The producer checks72 arbitrary small cost matrices against exhaustive
assignment optima. The independent checker reconstructs source RNG and2054
physical body cells, controls and global views, recomputes all498 score
matrices and checks integer dual feasibility/objective equality for every
selected permutation. It independently checks required support unions,
candidate selection, suffix counts, source/key/code hashes, and rejects a
damaged dual. Ideal theorem checks and finite fits remain separate.

An initial preparation invocation exited1 before any fit or inputs/report
write: the inverse ownership helper omitted setting current top to the IV.
The original producer is preserved; only top=h was added, before fitting.
See PREPARATION_FAILURE.md. Independent normalization verifies all corrected
inverse reconstructions, including nontrivial IVs.

Full data/corpus.json is untouched, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Original-length prefix cuts full[0:floor(2*n/3)) contain9IV+679body cells;
348suffix cells are outside fitting. Coordinates zero-based/header-inclusive/
half-open, body t=fullpos-1. Actual ciphertext was previously exposed but no
actual estimator call occurred. Inputs/report/audit bind exact source and
candidate key hashes. Neither ideal validity nor failed finite recovery is a
general cipher exclusion or a solution.

Next inference would need additional temporal coordination or independently
justified construction information. More assignment restarts cannot change
the already certified optimum of this frozen empirical objective.

Commands: uv run --no-project python -X utf8 -B
experiments/iv_temporal_assignment/run.py, then the corresponding check.py.
