# An arbitrary shared deck needs at least 22 read slots

For Naugam's fixed swap and rotation, consider an arbitrary
shared starting permutation, a contiguous read window,
and universal prevention of adjacent doubles. With either
raw0 framing, the full Eyes corpus requires K >= 22.
This excludes all offsets at smaller widths and does not
assume plaintext ties, a language or an affine key order.

Every move has at most one partner card. Before a card's
last emission, its single-card trajectory must account for
all of its earlier emissions, via rotation, its own read
swaps and partner swaps. Dynamic programming minimizes
its partner demand for every initial slot, allowing other
cards to make independent choices. A minimum-cost perfect
matching then enforces the same permutation at reset.
A total demand greater than the number of reads rules out
the actual mechanism. At K=11, D=9 and S=2, for example,
the lower bound is 3,074 moves against 1,036 available.

The all-offset unit-price scan starts with the untied
common-reset survivors of N500. Those contain no D=0
offset. It excludes 114 of 1,834 raw0-included survivors
and 104 of 1,852 external-raw0 survivors. Its width bounds
are 22 and 21 respectively. Fixed single-panel and
half-panel prices up to K=24 add no exclusions.

The external-raw0 trie counts the 918 distinct edges once
and makes each card share its common path before a split.
The unit trie test excludes 202 pairs, including 100 that
pass the per-panel bound. Two K21 candidates remain.
Adaptive integer prices prove both impossible:

| D | S | K | Minimum weighted demand | Available weighted capacity |
| ---: | ---: | ---: | ---: | ---: |
| 19 | 2 | 21 | 12,593 | 12,564 |
| 64 | 81 | 21 | 12,499 | 12,490 |

The two candidates are reflections and their certificates
use different price schedules. Combined, the tests add
206 exclusions in the external-raw0 framing. They leave
K22 unresolved in both. The supplied D33 S8 K41 example
passes these necessary tests. The included/external
unit per-panel lower bounds for that example are 255
and 250, and its external trie lower bound is 214.

Each exclusion has an integer cost lower bound. The
independent checker used literal rotating coordinates,
independent matching, and dual checks on saved
certificates. It verified the decisive K21 timing
certificates and all low-width cutoffs. All known-key
controls passed. The timing runner used full panel
lengths for the narrower controls; a follow-up also
passed both topology-matched K21 controls. Iteration
summaries and the exact prices of positive certificates
are retained, rather than every intermediate weight
array. No solver timeout or heuristic failure is used
as an exclusion.

All 1036 cells loaded and previously exposed, positions
zero-based, header-inclusive and half-open. Input and
code hashes are recorded in the result files. No shared
key or plaintext recovered.
