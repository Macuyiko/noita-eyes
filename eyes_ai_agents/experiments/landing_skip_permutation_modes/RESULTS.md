# Arbitrary-permutation landing skip

Any globally unambiguous landing-skip codebook for the Eyes needs
**at least 17 distinct inputs**, even with no proposed equal-input
ties. This holds for arbitrary permutations of the labels and does
not require ring geometry.

The certificate consists of seventeen observed trigrams ending in
label 60. For any two of them, all choices of ordinary or skipped
landing give conflicting assignments if both use the same
permutation. The separate per-older-label support bound was 14 on
the Eyes and 16 on both full controls.

| Data | Proposed ties | Literal classes | Pairwise mode projection | Closure of the selected modes |
| --- | ---: | ---: | --- | --- |
| Planted 0 | 0 | 1,007 | SAT | Conflict |
| Planted 0 | 93 | 914 | SAT | Conflict |
| Planted 1 | 0 | 1,004 | SAT | Conflict |
| Planted 1 | 93 | 911 | SAT | Fixed point with 740 partial maps |
| Eyes | 0 | 900 | SAT | Conflict |
| Eyes | 93 | 807 | SAT | Fixed point with 691 partial maps |

The pairwise check admits an assignment if each pair of maps can
potentially be the same code or potentially be distinct. Once modes
are selected, collisions force identifications. Closure repeatedly
merges those identifications and tests injectivity. A closure
conflict rejects that particular selection. Both known plants
replay all emissions and ties, so conflicts found on the plants
demonstrate that the projection admits spurious selections.

The separate support test found an 83-by-83 first-landing matrix
with exactly 17 entries per row and column, and another with
exactly 37. Each supports selected modes for all 93 ties. Both
plants passed this test at their actual degree of 42. This test
does not assign matrix entries to a common set of code permutations.
Its mode selections and the closure selections are independent.
The Eyes certificates therefore leave joint consistency and physical
completion open, including whether either alphabet size can work.

The audit independently checked the 17-class certificate, all
chosen modes against their literal branches, all pair projections,
exact local cover minima and every support certificate. The
preflight compares the analytic collision rule with explicit
readouts for 7,155 permutation pairs and covers with exhaustive
search on all 1,024 simple five-vertex graphs. The main launcher
reported a nonzero terminal code after writing the complete
result. The separate checks loaded and validated the archived data.

All calculations use the exposed 1,036 cells. The 1,009 tested
emissions start at raw index 3 with the two preceding cells as
state. Coordinates are zero-based, header-inclusive and half-open.
The receipts record exact input and planted key hashes. No Eyes
plaintext, key or physical codebook was recovered.
