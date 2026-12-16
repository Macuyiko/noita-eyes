# Shared-chart and common-reset constraints on the two-step wheel

The additive 83-position wheel has a contiguous input window of
width K, an arbitrary injective chart, and two steps a and b in
[K,83-K]. The controller can choose either step at every cell.
Add one common initial state and a common symbol chart to N1080.
No guessed plaintext equalities are used. The corpus has 1,036
cells in the ordinary framing and 1,027 when raw 0 is external.
Coordinates are zero-based, header-inclusive and half-open.

## Whole-corpus chart support

For each of N1080's 1,043 retained pairs, begin at the largest
legal width. Normalize the common initial wheel anchor to zero.
At each node in the ciphertext prefix tree, propagate permissible
wheel anchors toward and away from the leaves. A parent has one
post-step anchor for all its children, since their preceding
ciphertext is identical. For each occurrence of a label, project
its surviving anchors to chart positions. Intersect those
positions over all occurrences. Require a bijective placement
of the 83 labels. A matching plus alternating-cycle test removes
chart positions that no perfect matching could use.

These are monotone necessary conditions. If a pair fails at its
largest K, it cannot fit at a smaller width. The finite budget
was at most 20 propagation passes per pair at that width. All
pairs either reached a stable relaxation or were excluded:

| Framing | Additional exclusions | Stable pairs |
|---|---:|---:|
| Ordinary raw 0 | 294 | 749 |
| External raw 0 | 48 | 995 |

The four topology-matched controls retain every correct chart
position. Sixty-four small exhaustive controls check alternating
cycle pruning. The independent audit uses ordinary sets and
separate bipartite matching and reproduces all 342 exclusions.

## Checked exclusion for (41,42)

The step pair (41,42) survived the relaxation above. N1079
forces K=41 if this pair is used. For each framing, encode exact
chronology with a variable for the cumulative number of 42
steps. The two generated controls return full compatible
histories in active search. Both target models return INFEASIBLE
during presolve, with zero branches.

A separate CNF encodes every reachable wheel anchor explicitly.
It takes its domains from the physical transitions alone,
without the CP-SAT output chart or the propagation filters.
Each symbol has one coordinate, coordinates are distinct,
and one post-step anchor is used for all continuations of a
literal prefix. The known-chart controls are satisfiable.
For both full target framings, CaDiCaL produced DRAT proofs
within 200,000 conflicts, and drat-trim verified both. The
audit checks the hashes and reruns proof verification. CP-SAT
used 16 workers, 20 seconds per control and 40 per target.

The checked result excludes (41,42) at every legal width for
the common-reset model. This leaves 748 ordinary and 994
external cases unresolved after the stated filters and this
proof. Independent panel resets remain outside this result.
All target cells were previously exposed. Control feasibility
is not unique key recovery, and no target chart or plaintext
was obtained.
