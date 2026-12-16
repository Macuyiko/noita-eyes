# N928 ring geometry implied by the N927 input ties

Same reversible two-output model, full1036 loaded, raw0 external, raw1:3
initialization, all 82 jump values allowed. On each full N927 control and
the target, test every nonempty subset of H1/H2/H3 entry equalities. Equal
observed triples also always share their input. The ring is unknown.

At fixed start and jump, deleting one label can only change the selected
endpoint between two consecutive ring positions. The inverse gives the same
rule for different starts with fixed endpoint. In each equality class record
the required ring adjacencies. Degree above two or a closed cycle smaller
than83 disproves the scoped condition. An observed lag-two return forces jump
zero, otherwise zero is impossible.

For each class use a spanning forest of its directed start-to-end arcs.
Each remaining arc closes a signed cycle. A non-loop arc's full directed
distance is the shared jump plus either zero or one according to whether
the omitted label lay inside. Along a signed closed path, full distances
sum to zero modulo83. Intersect the corresponding necessary jump sets.
Merge classes whose jump is forced to the same singleton and reapply until
stable. This is an exact necessary-condition calculation, not a full ring
solver. Compare against N927 planted rings and its H2 witness. No target hints.

Check consequences against all five-label rings on representative exhaustive
local ties, and independently verify every source ring and all reported
target graph/loop certificates. Save exact causes and input, code, key and
corpus hashes. Finite budget 60 seconds between subsets per dataset, no retries.
All exposed, raw zero-based/header-inclusive half-open coordinates.
