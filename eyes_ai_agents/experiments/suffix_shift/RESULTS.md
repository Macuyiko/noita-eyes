# Shared shifts need a wider contiguous input window

A reversible two-eye register can implement each input as a cyclic
shift by u on the 82 admissible older-eye ranks. An arbitrary
middle-eye-specific permutation then determines the emitted eye.
An exact graph traversal found no cycle or within-component slot
collision under either tested rank convention and any tie policy.
This traversal does not solve the cross-component all-different
constraints.

The contiguous-input restriction fails without any plaintext ties.
The same pair (62,13) follows older eyes 48, 8 and 66 at E2 raw5,
W2 raw36 and W2 raw67. A fixed output permutation at middle eye
62 means that all three inputs must move their older eyes to the
same slot. The three ranks are 8, 48 and 65. The smallest circular
window containing them has width 43. Changing the order's origin
to start just after 62 translates all three ranks, preserving
the width. The audit directly enumerates all window origins.
Therefore 37 consecutive shifts cannot fit either convention.
An alphabet of 37 nonconsecutive shifts remains open.

All 1,036 cells were previously exposed. The analysis uses raw3
onward after the shared raw[1:3) warmup, with raw0 external.
Exact hashes are in result.json.
