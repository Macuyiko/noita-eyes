# Conditional restrictions on hidden packet systems

Under the main entry-trimmed repeated-input hypotheses and a common
global visible-eye action, any nontrivial equal-sized invariant block
system on the large orbit needs at least four blocks. Adding the
gap-independent full Caboose hypotheses raises this to six blocks.
These are restrictions on a proposed mechanism and plaintext ties,
not unconditional ciphertext facts or a recovered cipher.

The main component has 68 eyes. The labels [65,26,40,21] must belong
to different blocks: assuming any pair lies together propagates under
the observed maps and their inverses to a block containing 68 labels.
For full Caboose the component has 74 eyes and [21,13,51,19,54,44]
are similarly pairwise incompatible, each assumption forcing 74 labels.
A nontrivial equal-sized partition of an orbit of at most 83 labels has
block size at most 41. The forced closures therefore contradict every
same-block assumption among the respective listed labels.

This is broader than a separable row/column action: blocks may permute,
and each block may undergo a different internal permutation. It therefore
also restricts hierarchical arrangements that retain fixed packet membership.
No claim is made about rules which transfer cards between these blocks,
or about a visible action without an invariant block system.

All orbit sizes from the large component size through 83 and all proper
factorizations n=k*d were checked for these explicit clique obstructions.
They exclude 13 of 53 dimensions for the main hypotheses, and 12 of 31
for the stronger full hypotheses. The other dimensions are UNRESOLVED,
not known compatible. Prime orbit sizes have no nontrivial equal-sized
block system and do not appear in the factorization count.

Two earlier attempts to recover arbitrary hidden blocks failed their gates.
The labeled CP-SAT formulation and the pair-relation SAT formulation each
timed out on all three planted 80-eye 10-by-8 systems at ten seconds per
solve. Neither formulation was run on the actual Eyes. These failures
remain in result.json and pair.json and support no model exclusions.
The pair encoding agrees with an exhaustive small-partition oracle on 32
fixtures; the negative full seven-cycle fixture is rejected. Those checks
validate small decisions, not the failed large recovery method.

The separate capacity calculation requires no partition recovery. It uses
set-based equivalence closure and a fixed 257-order greedy clique budget.
Every recorded exclusion is independently replayed by union-find. The
same budget is applied to all three plants: none of their true dimensions
is excluded, and every generating same-block pair has closure capacity
at most eight. The incompatibility cliques are certificates, not claimed
maximum cliques or a complete decision procedure.

Maps are rebuilt directly from the sole data/corpus.json. Their exact
raw coordinates and hashes are in capacity.json. Coordinates are zero-based,
header-inclusive and half-open for intervals. All 1036 symbols are loaded;
the selected windows are explicit hypotheses. All target data has prior
exposure. There is no held-out key prediction, language inference or
statistical significance claim. N494's older overlapping-window conclusions
were not imported into this test.

Commands: run.py (labeled gate), pair.py (pair gate and tiny oracle), and
capacity.py (explicit certificates), using the installed uv Python runtime.
The mechanism and plaintext remain unsolved.
