# N747: low-rank reflection fails the planted recovery gate

**UNKNOWN: no compatible main-component chart recovered. Actual ciphertext
fitting was not attempted.** This tests a different numerical inference
principle from the earlier endpoint SAT, Hungarian chart annealing, and lazy
graph-cut searches. Its failed positive gate is not a pair-family exclusion.
No physical cipher key or plaintext is supplied.

## Frozen test and outcome

For a chart of unordered card pairs, the incidence matrix B gives G=B B^T:
diagonal2, binary off-diagonal entries, positive semidefinite, rank<=13.
Observed relative-action maps must preserve G entries. A reflection iteration
alternated exact transported binary matrices with rank13 PSD projection.
Acceptance required reconstruction of an exact simple thirteen-card root graph
and four explicit relative card permutations, not a small numerical residual.

The first test reused the EXPOSED N686000 geometric plant, whose largest label
component has67 symbols and map domains24/28/25/9. Actual domains on the forced
68 component are26/28/27/11. This plant is not a full physical 1036-cell cipher
source, nor a statistically hardness-matched control. The known true chart was
used only for preflight, not as an initialization or fitting hint. The method
sees only the partial maps and their forced main labels.

Sixteen independent processes, seeds747000..747015, one BLAS thread each,
180seconds per dataset, no restarts or parameter tuning. The parent completed
in180.058s. Worker loops ran179.156..179.305s, accounting for process startup
against the common deadline. They performed629099..642518 iterations each,
10166432 total. The best squared rank/PSD defect was47.62116576938247,
at seed747013 iteration12200. The true chart has zero defect. No worker returned
an accepted chart. Iterations are numerical updates, not distinct keys.

The frozen positive gate therefore stopped before the fresh plant and actual
fit. No changed rank, restart schedule, extra seeds, or extended time was tried.
There is no CP-SAT presolve/search phase in this method; CPU loops and explicit
iteration counts establish that the numerical search actually ran.

## Checks and precise scope

Preflight verifies the planted true matrix satisfies every transported entry
and both projections, and exact root reconstruction returns a valid chart and
relative permutations. An auditor checks512 exhaustive nearest-binary projection
comparisons,32 independent SVD-versus-eigen PSD projection checks,24 fresh dense
partial root graphs, and16 single-entry malformed-matrix rejections. Every
returned root is checked by its explicit incidence matrix and every relative
map by its explicit card permutation. Audit PASS. Numerical optimization
trajectories and their reported best residuals are diagnostic; they were not
independently rerun. Floating-point residuals are not certificates.

The dense partial root reconstruction has an elementary scope guarantee: with
at least67 of the78 edges of K13, all13 card vertices occur, and at most one
has degree<=3 (two would require at least17 missing edges). All remaining card
stars are cliques of size>=4 in the line graph. For two adjacent edge-vertices,
their common neighbors consist of the other star edges and at most one isolated
triangle edge. Extracting the nonisolated clique recovers each large star; any
remaining one-ended incidences form the single small star. Explicit complete
matrix replay is still required to reject non-line-graph candidates.

All1036 cells of data/corpus.json are read and its hash is recorded. Reducing
to the necessary main component is explicit; no truncated analysis corpus or
benchmark substitution is used. The same four raw zero-based/header-inclusive/
half-open common-input hypotheses are retained and listed in result.json.
Actual data and the paired source were already exposed. There is no blind
prediction, null test, significance claim, family exclusion, or key recovery.

This method does not clear its own recovery gate. Stop unchanged reflection
time/seed/rank variants; the next step needs different identifying information
or a substantially different recovery principle. Existing thirteen-card
compatibility questions remain open. The puzzle remains unsolved.

Reproduce with `uv.exe run --no-project --with numpy==2.5.4 python -B
experiments/pair_rank_reflection/run.py` and the corresponding `audit.py`.
Exact corpus/source/plan/producer/preflight/fit hashes are in result.json;
the independent-check receipt binds its result and auditor hashes in audit.json.
