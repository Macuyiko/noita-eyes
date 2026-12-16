# N201: equal-row membership feasibility as interval circulation

Frozen before evaluation. Same N188/N200 IV/common83reset/non-top emit-swap-
arbitrary82reserve/support<=30 model. For a partial injection G and observed
positives, test finite M[t,x] respecting ALL assigned-edge equalities and a
COMMON row count<=30. This relaxation is necessary for a full G/A completion,
not sufficient for one. No unknown G search, actual Eyes partial scoring or
language/crib fitting is authorized by this validation/profile.

Derivation: each open path of length L has binary diagonals a_s, s0..T+L-2.
Diagonal s contributes one active cell at each row in
[max(0,s-L+1):min(T,s+1)). Its variable is forced1 if N200's D contains s.
Thus represent it by an interval arc start->end with lower bound forced0/1,
upper1. Aggregate identical interval arcs by summing bounds; integer solutions
can be disaggregated into distinct forced/optional binary diagonals. Closed
cycles contribute forced count c equally to every row. Optional cycle residues
can be set0 without loss for an upper-cap-only feasibility question: deleting
them subtracts the same count everywhere. Add return arc T->0 capacity cap-c.
A feasible integer circulation selects intervals with equal coverage k on all
rows, total membership c+k<=cap. Conversely every such finite membership table
gives this circulation after optional cycle residues are deleted. This does
NOT prove completion by unassigned permutation edges.

Use deterministic pure-Python Dinic on standard lower-bound reduction.
Retain every feasible primary arc-flow witness. Infeasibility requires either
direct positive-row/cycle-cap witness or a super-source cut of capacity<total
required demand in the transformed residual-capacity network. Independent
certificate checks must verify original bounds/conservation or cut capacity.
No native solver UNSAT or timeout is an exclusion.

Tiny exact recovery oracle BEFORE profiles: m1..3,T3, ALL partial injections,
ALL positive masks and caps0..m. Enumerate ALL binary M tables, filter direct
edge equalities and common row count, then downward-close allowed positive
masks for each cap. Compare circulation feasibility for every case. Record
exact rolling receipt and every strict strengthening over N200 positive closure.
Include the explicit path0->1,T3,positives(0,0),(2,1),cap1 example: positive
row cap passes but common-row completion fails (diagonals a0=a3=1).
At cap2 it must have a membership/flow witness.

Profile SAME N200 source bank, intentionally previously exposed and supplied
u/true edges, NOT fresh blind recovery or rescue of earlier gates. Verify
N200 input/report/audit/helper hashes. All12 original/global/control datasets,
all12 depths0,8,...,80,82. Compute flow for every base state. Also sample up to32
candidate edges per depth that passed N200 positive closure, sorted by endpoint
rank in the source reveal order (transported for globals); this is a frozen
covariant subset, not all remaining candidates. Evaluate all sampled cases
with same cap30/method, even if base itself was infeasible. No ranking/adaptive
resampling/retries/fit. Sampled counts are not full candidate-domain exclusions.
120s safety per dataset checked between cases; interruption UNKNOWN, no claim.

Controls as N200 preserve true-head split counts/IVs, not motifs/all-head counts.
They receive supplied source partial edges; rejection excludes ONLY that scope.
Nested depths/related globals are dependent, not independent replications.
All original/global bases and any sampled true-edge additions must be feasible.
At full G, minimal forced row count agrees with exact required support. No suffix
enters the profiles. A source-bank profile pass is NOT unknown-key recovery.

Independent checker regenerates tiny table oracle, all interval arc schemas
from separate finite cell equality-graph components, every witness/cut and
sample-selection scope, transported endpoint invariance, hashes and source-bank
prerequisite receipts. No producer/flow-solver imports. No fitting actual data.

Sole data/corpus.json full1036 SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
all previously exposed, unchanged. Prefix9IV+679body cells from original
full[0:floor(2*n/3));348suffix excluded. Coordinates zero-based/header-inclusive/
half-open, t=fullpos-1. No key/plaintext/language/historical construction claim.
