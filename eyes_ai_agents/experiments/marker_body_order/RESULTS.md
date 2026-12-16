# Marker first-column order is compatible with the body prefix tree, not unique

The observed stable BWT first-column order is
`E1,W1,E2,W2,E4,W4,E5,E3,W3`. It keeps all four nontrivial literal body-prefix
groups contiguous. Thus the external claim of trie compatibility is reproduced.
It does not supply an independently unique decoded body order.

The complete groups, with body-prefix depthd corresponding to raw[1:1+d], are:

| Group | Shared-prefix depths |
|---|---|
| E1,W1,E2 | 3..24 inclusive |
| W2,E3,W3,E4,W4,E5 | 3..5 inclusive |
| E3,E4,W4,E5 | 6..9 inclusive |
| E4,W4,E5 | 10..20 inclusive |

Repeated depths represent the same nested clade, not independent supports.
All groups were extracted, with none chosen for favouring the marker order.

Using precisely the same stable third-digit sorting on all168 N248 valid
successor trails yields45 compatible cases. The168 trails give14 distinct
first-column orders, of which4 are compatible. Among the60 trails beginning
atE5,30 are compatible. All9! arbitrary row orders contain864 compatible
orders; the sibling-factorial tree formula independently gives the same count.

These are finite combinatorial counts, not a probability model or p-value.
Alternative trails share all bodies and markers, and are not independent
replications. In particular, the rare unrestricted row-order fraction does
not describe the relevant marker-conditioned ensemble, where compatibility
is much more common. BWT validity or exact!Fi was not used to filter this test.
No unique body order or decoding rule follows from contiguity alone.

The useful conclusion is limited: the specified marker construction is
compatible with literal prefix organisation, but that organisation gives
weak discrimination among its graph-compatible alternatives. Do not turn
'trie-compatible' into 'independently decoded' without further constraints.
No Finnish plaintext, key, cipher mechanism or solution is established.

Full1036 sole corpus loaded; bodies explicitly full[1:n],1027symbols. All
target data previously exposed, including first-ten-symbol previews before
the protocol. Coordinates zero-based/header-inclusive/half-open. No fitting,
language scoring, transformed body, source substitution or target holdout.

Before target, a supplied four-leaf/two-clade fixture has exactly8of24 valid
orders, with valid/invalid examples. Independent checker builds actual clades
from pairwise LCP threshold components instead of prefix dictionaries; checks
contiguity with bit-run counts instead of positional span; verifies all168
trail outputs and all9! failure-histogram entries; checks the sibling-factorial
formula and current input/plan/code/result hashes. Fresh auditPASS.

Exact hashes and full output are in result.json/audit.json. Commands:
```
uv.exe run --no-project python -X utf8 -B experiments/marker_body_order/run.py
uv.exe run --no-project python -X utf8 -B experiments/marker_body_order/check.py
```
No model, group, ordering or selection rule changed after evaluation.
