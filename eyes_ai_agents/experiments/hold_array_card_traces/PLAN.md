# Complete one-card observation traces in the frozen hold array

Same N323 local model, sizes and reset semantics, without a new key search.
Test exactly its14first-hit survivors: h0 m37..41; h1 m33..41. No model/size/
window/step/first-cell additions. For each label and each panel, project every
output to the binary event 'this label emitted'. Compute EXACT initial-position
domains of that one-card automaton, allowing a separate input choice for each
card projection. Intersect over common-reset panels and check unique initial
positions by bipartite matching. Shared input choices across different cards
are NOT enforced: a pass is a relaxation, not dynamic compatibility or a key.

The one-card forward transition for code p: active position p emits and moves
to hold L+p; hold L+p releases to active(p-1)modL; any other active position
shifts left1; any other hold stays. Output event must match at EVERY step,
including non-occurrences. Backward bitsets compute allowed initial positions.
An empty intersection or Hall deficit falsifies this precise common-reset
size/model. A per-panel empty domain would falsify even arbitrary resets for
that size. No success claim from mere absence of an obstruction.

Before target: n2..7, all m<=n/2 and binary patterns length0..6, compare exact
projected domains against ALL code words from ALL initial one-card positions.
Fourteen fresh known83-card keys, nine reset panels per case, actual body/full
lengths, no coverage conditioning: all true initial positions and a matching
must survive. The tiny oracle includes physically impossible binary patterns
as exact negatives, with no fitting/selection.16global raw-label bijections get
the identical14domain/matching computations; invariance controls, not nulls.

Budget:14full-corpus problems plus16exact renamings; deterministic O(length)
bitset passes per label/panel, one matching each, no optimizer or timeout gate.
Full sole1036corpus loaded; h1explicit1027. All raw data pre-exposed. Retrospective
necessity test, not blind split/forecast/significance. Raw coordinates zero-
based/header-inclusive/half-open; local t=raw-h. No cross-panel joins.
Independent checker uses forward origin-set propagation vs backward bitsets,
direct physical position maps vs mutable array fixtures, independent matching/
Hall audit, exact oracle, prior/corpus/fixture-key/plan/code/result hashes.
Stop after these14cases; no automatic two-card/full-key solver after a pass.
