# N683: pointwise fixed-pair stabilizer and noninvolution support

Frozen before finite tests, 2026-11-12. Same conditional13-card unordered-pair
readout plus5 separate auxiliaries/four corrected trimmed read-head words.
No plaintext, mechanism or pair labeling is established. Native N682 failed
its blind source check; this deduction must not reinterpret that as success.
All1036 symbols remain in data/corpus.json, previously inspected. Raw indices
zero-based/header-inclusive/half-open. Four window offsets1..L-1 as N682.

For any graph F of observed pointwise fixed unordered card pairs, let z be
the number of card vertices absent from all edges, and t the number of
components that are single edges. Claim: its pointwise edge stabilizer is
C2^t x S_z. Every non-single-edge component has a vertex fixed as the
intersection of two fixed edges; its adjacent endpoints are consequently
fixed, propagating through the component. Single-edge ends may swap, and
uncovered vertices may permute arbitrarily. These are independent and complete.

Thus if z<=2, every possible stabilizer element squares to identity. The
observed distinct chain51->26->20 under the stutter cannot then occur.
In a valid pair chart at least three cards must be absent from ALL observed
stutter-fixed pair labels. Their endpoint union has size at most10. The
main68-symbol component cannot contain any of the5 auxiliaries, so its
eight observed fixed labels always obey this bound regardless of auxiliary
choice. Any additional observed fixed labels that are pairs obey it too.
This is an exact necessary chart constraint, not a pair-family exclusion.

Falsifier: any permutation pointwise fixing F but missing the claimed group
form/order; or a noninvolution with fewer than three uncovered vertices.
Budget: exhaustive n2..6 card graphs and all permutations via fixed-edge-mask
subset accumulation, no timeout-based exclusions. Check group order2^t*z!
and noninvolution count2^t*(z!-I_z), where I_z counts involutions. A separate
auditor enumerates allowable perfect matchings directly from per-card domains,
not fixed-edge-mask propagation. Explicit13-card positive/negative examples
check the boundary, including a3-cycle and an11-card-supported fixed graph.

Count the exact fraction of r=8/9/10 uniformly chosen distinct K13 edge sets
with support<=10 using inclusion-exclusion; verify small cases exhaustively
and independently check13-card counts through a support-size recurrence.
These are search-volume counts, not a null-model p-value or confidence in
the mechanism. No fitting/selection/holdout or language analysis is performed.

Post-evaluation diagnostic on all16 N682 final charts and its known source:
record fixed support and whether they violate the new necessary condition;
never alter scores, gates, parameters, or call the failed search successful.
Reconstruct actual four partial maps/core/fixed labels from the full corpus.
Record exact code/input/helper/source/parameter/result hashes and ledger;
run baseline verifier. This extracts new joint fixed-edge structure beyond
N635's marginal cycle-type/group-size bound, not another endpoint search.

Analytical extension, frozen before its additional checks: the stabilizer's
action on covered cards has exponent two. Any pair whose first three orbit
points are distinct must therefore have at least one uncovered endpoint.
The number of uncovered endpoints is invariant along that orbit. Verify
this for all small enumerated stabilizer elements and record the same
post-evaluation source-chart diagnostic. The group model and failed N682
gate stay unchanged; this is another consequence of the proved structure.
