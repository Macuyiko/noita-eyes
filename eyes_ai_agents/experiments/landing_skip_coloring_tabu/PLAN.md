# Direct coloring search on fixed supports

Color each N964 forced edge component with one of K inputs.
Incompatibilities are same source, same target, and forbidden
shortcuts. Use a direct tabu search over this unweighted graph,
minimizing monochromatic conflict edges and pinning only the
sorted row-0 color names. Start each restart with randomized
greedy coloring. Maintain incremental neighbor color counts.
At each step consider a random sample of 24 conflicted movable
vertices and all other colors. Permit improvement past tabu
only when a new run minimum would result. Restart after
8,192 moves without a new restart minimum.

Construct one full noncyclic control at each K=17,37. Use the
N961 single-swap shift-five map and the first K-1 allowable
translation offsets in its recorded maximum book. Conjugate the
two books with fixed seeds 966017 and 966037. Generate one uniform
input draw per equivalence class of the 93 tied raw coordinates,
with the actual panel lengths and raw[0:3] initialization. Verify
each complete book globally in all states and replay all inputs.
Known colors are withheld from the search. Each degree runs
sixteen independent workers of 150,000 moves with seeds
966100+K*100+worker and a 60-second external aggregate guard.
Check every worker's best assignment and conflict count. A degree
can attempt the matching N964 Eyes refit only if its own control
returns a full witness. Use identical search and budget there.

Preflight incremental accounting every 1,024 moves on the planted
graphs, plus exact enumeration on small positive and negative
graphs. Search failures and positive conflicting scores leave the
exact fixed-table problem open. Any zero is independently checked
by reconstructing all maps, checking every state and inverse, and
replaying all 1,009 emissions and 93 ties. A physical Eyes witness
would show compatibility only. It would not establish plaintext.
All actual data are exposed and no held-out prediction is claimed.
Coordinates are zero-based, header-inclusive and half-open.
