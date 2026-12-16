# Use repeat crossings to bound OMIT_PREV startup mismatches

If a rank-tied passage has isomorphic outputs, a label class cannot
span the boundary between an unequal-slot start and an equal-slot
suffix. Compute the permitted cuts directly from the two Eyes windows.
Intersect them with independently checked local reachable-prefix bounds
for the 15 N1215 rules. Reuse the completed native verdicts only for
rules whose new bound entirely fits their tested slot allowance.

Rebuild the 1,310 unique noncommuting K=27/37 recipes of N1212 and check
both local windows for each. Use the N1215 bounded prefix engine with
100,000 nodes per window. Record all necessary cut sets, wall time and
caps. A cut survives this necessary screen if its length is locally
reachable and it crosses no repeat. Independent initial labelings
and omitted cards are deliberately allowed in the local relaxation.
A surviving cut is not a whole-panel trace.

Confirm the theorem with an independently simulated finite grid
containing both exact-isomorph transients and repeat-crossing failures.
Audit the corpus cuts, source hashes and the rule identity against
the earlier 15-rule native batch. All Eyes data is exposed. A later
native re-evaluation must pass a dirty-start recovery control before
using any negative verdict beyond the N1215 batch.
