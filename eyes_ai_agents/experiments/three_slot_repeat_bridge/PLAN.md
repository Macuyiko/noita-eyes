# Same-panel input equality by tracing only the repeat and its gap

Use the identical N978 H1 E2 plant (seed 978000), fixed 27/9/4 recipe,
full E2 raw [3:118) body, and independent E2 entry deck. Keep the exact
mirrored physical network and equal internal types and next-use arcs
for E2 [41:71) and [76:106). Replace globally named chains with a
local origin offset, propagated through the first window and five-cell
gap. The second-window root at offset k must receive an arc from that
region carrying origin k. Parent input repeats by equal type; a gap-only
chain carries the sentinel and cannot masquerade as a first-window chain.

Two matching word copies necessarily have these edges. Conversely,
each root at offset k in the second copy with the expected incoming
origin continues the chain starting at offset k of the first. Equal
internal arcs and types transport the whole repeat. No other panel or
common reset assumed. All 1,036 cells are previously exposed.

Use same full source, no hints unless pinned. Require source-pinned
replay (1 worker/15s), then blind compatible-word replay (16 workers/120s)
before actual E2 under the same blind settings. Use native solver
verdicts only after independent replay and check small cases for
equivalence with literal word equality. Proof needed for exclusion.
Fallback when blind fails is to record the exact gate outcome.
Coordinates zero-based, header-inclusive and half-open.
