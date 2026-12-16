# Binary-time PaInleSS tests for the eight remaining backbones

All eight physically pinned 115-cell, 30-tie controls pass.
The four path layouts also pass blind recovery and return native
UNSAT on full actual E2. The tail edge and all three forks reach
blind search and time out. Their actual arms remain unrun.

| Topology | Blind planted | Actual Eyes |
| --- | --- | --- |
| edge_T | UNKNOWN | Unrun |
| fork_HH | UNKNOWN | Unrun |
| fork_HT | UNKNOWN | Unrun |
| fork_TT | UNKNOWN | Unrun |
| path_HH | SAT, 83.07 s | Native UNSAT, 68.26 s |
| path_HT | SAT, 84.52 s | Native UNSAT, 68.10 s |
| path_TH | SAT, 87.46 s | Native UNSAT, 50.75 s |
| path_TT | SAT, 34.32 s | Native UNSAT, 42.47 s |

All seven workers searched on each actual arm. The independent
audit regenerated all 20 CNFs, checked native assignments and
replayed every witness forward and backward, including all H1 ties.
No actual positive witness resulted. Native UNSAT is provisional
here because this solver run generated no independent certificate.
The unchanged N984 edge-H proof timed out again in Linux
backward checking at 360.60 s. It remains unresolved.

E2 raw [3:118), arbitrary entry deck, cap38 unnamed leaves,
three named input pairs, all 30 proposed H1 equalities. All 1,036
canonical corpus cells exposed, coordinates zero-based header-inclusive
and half-open. Independent entry deck, no H2/H3, plaintext or key.
