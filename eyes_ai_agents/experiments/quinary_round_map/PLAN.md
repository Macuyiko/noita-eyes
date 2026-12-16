# A reversible three-digit round rule for E4/W4

Treat the forward E4/W4 ciphertext correspondence as a
partial map of eye labels. Hypothesize that it is a power
of F(a,b,c)=(b,c,a+f(b,c)) over the canonical quinary
direction digits. The same 25-entry function is reused
each round. Check powers 3, 4 and 5, with every permutation
of the three digit coordinates. This is a candidate for
the relative map, without assuming equal plaintext.

Fit the first 22 aligned cells of the 34-cell match.
Freeze the first consistent function per setting in
lexicographic search order, filling unassigned entries
with zero, and evaluate only new pairs in the remaining
12 cells. Separately check full-match feasibility with
the same search budget. Exact search enumerates the
intermediate digit sequences, then uses the most
constrained pair first, at most 5000 branch nodes per fit.
Run the identical procedure on 16 frozen global relabelings
of the 83 symbols. These preserve the map graph, repeat
pattern and overlap of source and destination labels.
Data and evaluation positions were already exposed.

Positive plants use a known function and three to five
rounds with injective output. The same fitting protocol
must accept known-compatible plants. Compare solver
decisions to a separate SAT encoding on the target and
replay every returned full or frozen witness literally.
UNKNOWN is not an exclusion.

## Separate round tables

Repeat the same frozen search and evaluation with a distinct
25-entry function at each round. This isolates the cost of
reusing a table from the restriction imposed by the rotating
coordinate rule itself. Same datasets, branch and SAT budgets.
Use positive plants with independent round tables and report
actual reserve hits against the identical control fit budget.
