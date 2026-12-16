# Fixed-head XGAK change bounds for the opening cohorts

For E1/W1/E2, W2/W3, and E4/W4/E5, use raw[0:50) or
raw[1:50). A column is a change if not all panels use
the same input head and associated fixed update. For
each pair of positions with differing repetition status
among the cohort, at least one change lies in the
closed interval between those positions. A common
starting deck additionally forces a change at the
first ciphertext split. Compare independent resets.

Compute the exact minimum and the positions appearing
in any/every optimal change set by dynamic programming
over allowed common-input runs. This is the exact
interval relaxation only. Do not interpret its
witnesses as physically realizable keys or plaintext.
Audit with interval stabbing and exhaustive tiny cases.
No language, alphabet cap or stutter alignment assumed
beyond equal raw time within these selected cohorts.
All cells exposed, input hashes and coordinates retained.
