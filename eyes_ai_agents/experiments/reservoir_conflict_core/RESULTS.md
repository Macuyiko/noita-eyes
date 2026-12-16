# Reduced equality certificates for the deterministic reservoir

The shared-reset, fixed-head, one-swap reservoir is
inconsistent under the following retained equality subsets.
Each subset alone still forces the same 69 initially hidden
labels, and each reduced system was solved again with the
selected groups and branch checks fixed as assertions.

| Policy | Retained groups | Branch checks after body depth |
| --- | --- | --- |
| full139 | 79 of 139 | 2, 5, 9, 20 |
| P4 | 52 of 138 | 24 |
| P4_data | 73 of 138 | 2, 5, 9, 20 |

The depth-24 prefix is shared by E1, W1 and E2. Their next
eyes are 80, 29 and 69 respectively. With the 52 retained
P4 groups, agreement of each head's next card across those
three suffixes is sufficient for the contradiction. Next
reads at the other branching prefixes still have to use
distinct heads, but their suffix-load agreement checks are
omitted. The E4/E5 seam repair therefore does not remove
the reservoir obstruction.

A separate singleton test with full139 also reproduces
UNSAT at depth 24. The pinned rerun returns UNKNOWN at
the other four depths. An exploratory run returned UNSAT
at depth 5, but the same time-limited rerun did not confirm
it. The reduced-core run does not claim minimum group sets.
The first multi-policy attempt stopped without a receipt
when a repaired-policy recheck did not return UNSAT.
The revised run pins the reduced selectors as assertions
and verifies each reduced case.

The independent checker reconstructs all 69 forced hidden
labels from the retained groups and checks raw branch depths
and input hashes. All 1036 exposed cells, raw 0 external.
The equalities remain hypotheses. No key, plaintext,
prediction split or exclusion of other update architectures.
