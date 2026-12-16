# The ring can satisfy H3 once both outputs of its starting state lie inside the alignment

Dropping the first retained E4/W4 input equality, E4[69] =
W4[72] in input space, restores compatibility with one shared
83-label ring. The returned ring satisfies all 32 remaining
H3 equalities, E4[70:102) versus W4[73:105). It replays all
1,009 emitted cells across all nine panels, forward and backward.
For the omitted pair its inferred jumps are 35 and 73.

Dropping the last equality instead leaves the remaining 32
equalities infeasible. CP-SAT returned infeasible and an
independent Glucose4 proof against the Boolean formula passed
DRAT-trim. This establishes that deleting the first equality
is sufficient, while deleting the last is insufficient. The
other individual deletions were outside the comparison.

In the first retained equality of N931, the state uses
E4[67] and W4[70], which precede their respective aligned
windows E4[68:102) and W4[71:105). With that equality removed,
every remaining state uses two ciphertext symbols inside the
aligned windows. The deletion also removes the sole anchor
for the previous restricted rank-difference chains. The test
recomputed all residue bounds from the surviving ties, yielding
zero when dropping the first tie and 26 when dropping the
last. It dropped the H3-specific symmetry orientation along
with the first equation.

The recovered order uses all 82 jump values across the corpus
and satisfies zero assumed H1 and H2 equalities. Those
retrospective scores leave open whether some other ring
can satisfy any of those policies jointly with the trimmed H3.
The witness supplies no plaintext interpretation.

All four known-key control checks passed. Both integer cases
reached active search using 16 workers. The Boolean search
for the drop-first case reached its 60-second wall guard.
The initial driver used a shared Z3 context from two threads
and lost unsaved integer records when the drop-last builder
failed. The repair prepared the missing formula sequentially,
retained the completed timeout and reran both short integer
calls to persist their output. The original code and logs are
preserved. No conditions or budgets changed.

The audit reconstructs the two scopes and their residue
bounds from raw positions, checks proof and log hashes, and
replays the witness with a separate physical implementation.
The sole 1,036-cell corpus and both full source controls were
loaded. All data were exposed. Coordinates are raw, zero-based,
header-inclusive and half-open. The full N931 exclusion stands
for its original boundary assumption.
