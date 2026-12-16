# N199: multi-lag estimator fails even with supplied true head

No new Eyes mechanism, key, language or plaintext was recovered. This fresh
conditional calibration fails: all four original/global source views finish
but selected required supports are77..80, versus the planted30. All unknown-head
and actual Eyes jobs remain UNRUN. This is not an arbitrary-reserve exclusion.

The N188 IV-swap/common83reset/non-top emit-swap-arbitrary-reserve model is
unchanged. The new estimator explicitly coordinates powers G^1..G^8 using
adjacent and longer-gap empirical frequency cross-moments. It starts from an
exact lag1 assignment and greedily takes the best strictly improving image
transposition, checking every3321 neighbor per pass, with at most64 moves.
Correct initial top u is SUPPLIED; G/A remain unknown. This conditional test
does not establish unknown-head recovery even in the event of a pass.

## Frozen-source outcomes

| Dataset | Stop | Moves | Selected support | Suffix membership |
|---|---|---:|---:|---:|
| Source199001 | Local maximum | 14 | 79 | 336/348 |
| Related global199101 | Local maximum | 18 | 77 | 341/348 |
| Split-token shuffle199201 | Local maximum | 17 | 79 | recorded in report |
| Source199002 | Local maximum | 18 | 80 | 346/348 |
| Related global199102 | Local maximum | 18 | 79 | 341/348 |
| Split-token shuffle199202 | Local maximum | 18 | 80 | recorded in report |

All6 finish in about2.62 total fit seconds, no timeouts/retries. There are103
accepted moves,109 visited states and361989 complete neighbor evaluations.
No state meets the30-selector gate. Selection is minimum exact prefix support,
then higher objective, then earliest visited step, fixed before suffix use.
Wide support and high suffix admission are not character prediction accuracy.
Renamed views are dependent and label-order tie breaking can choose different
initial optima/paths. Controls preserve true-head split counts and IVs, not
all-head counts or motifs; no Noita significance claim follows.

The ideal-data argument extends N198: every lag's true permutation power
maximizes its cross-moment assignment by the squared-temporal-column-distance
identity. Their sum is therefore maximized by the true G. All442 tiny ideal
G/A cases verify each lag optimum and joint score bound, including empty A.
Uniform independent selectors are a synthetic-source assumption, not a fact
about Noita. Lag/time observations overlap and are not independent replications.

## Post-fit diagnostic: objective mismatch, not merely local trapping

Only after freezing all candidates, evaluate the supplied true G on the SAME
empirical objective. It is feasible with exact prefix support30 in every case,
but scores LOWER than every visited candidate, including initialization:

| Dataset | True G score | Initial score | Selected score |
|---|---:|---:|---:|
| Source199001 | 3081479 | 7738136 | 8790611 |
| Related global199101 | 3081479 | 7657736 | 8919086 |
| Source199002 | 2765435 | 3651217 | 7549697 |
| Related global199102 | 2765435 | 3662417 | 5483477 |

All scores share integer scale129600. This is direct evidence that increasing
this unconstrained empirical score does not select the planted key on these
samples. It does not prove every optimum has large support or establish
population/sample asymptotics. More optimization alone cannot turn this
objective into demonstrated key identification. No new fit or gate rescue
was performed after inspecting truth.

Selected-key successor accuracy is4,7,6,7 of82 in the respective views, from
initial7,8,5,6. These post-fit diagnostics do not meet the mechanical gate.

## Verification and scope

Independent checker imports no fitter: reconstructs source RNG and2054 physical
body cells, global views and exact shuffled token controls; normalizes token
ownership separately; computes C_l by weighted matrix multiplication instead
of producer outer products. It verifies six initial assignment integer duals,
all109 states' scores/support/key hashes, EVERY361989 neighbor score using
reverse-order permutation composition, batch hashes, best moves/ties/stops,
selection and suffix counts. A damaged batch digest is rejected. This digest
check is not a separate full malformed-report run.

64 tiny random objective/batch cases are independently regenerated and checked
with scalar powers, and all442 ideal cases are exhaustively audited. Producer
also checks72 tiny assignment matrices against exhaustive optima. Both producer
and independent checker exit0. The separate post-fit truth diagnostic binds the
original report/audit/checker and performs no search. Exact source/candidate-key,
code/input hashes and pinned NumPy2.5.4 binary hash are retained.

Sole full1036-cell data/corpus.json remains unchanged, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Original-length prefix cuts full[0:floor(2*n/3)) give9IV+679body fit cells;
348suffix cells are outside fitting. Coordinates zero-based/header-inclusive/
half-open, body t=fullpos-1. Actual ciphertext was previously exposed but no
actual estimator call was made. Puzzle remains unsolved.

Further inference would need to enforce the small-support temporal geometry,
or obtain independent construction information. Neither the ideal theorem nor
this finite estimator failure is a language/general-cipher exclusion.

Commands use uv run --no-project --with numpy==2.5.4 python -X utf8 -B followed
by experiments/iv_temporal_multilag/run.py, check.py, truth_diagnostic.py.
