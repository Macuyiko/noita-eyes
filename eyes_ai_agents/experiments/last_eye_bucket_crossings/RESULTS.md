# Last-eye bucket exclusion depends on one entry cell

N1084 forces the unique three-label bucket to be {1,2,35} if the
eight selected passage maps extend to permutations of the full
83-symbol chart preserving the buckets that remain after the last
eye is dropped. Any further full permutation preserving those
buckets must keep the three-label bucket invariant.

Search all 45 unordered panel pairs, all shifts and all valid
window starts with raw positions at least 1, including nonoverlapping
windows within a panel. For each start extend to the largest valid
partial bijection to the right. An extension cannot reduce repeat
checks or discard an already observed crossing of the forced bucket.
Record the largest number of repeat checks, defined as length minus
the number of distinct symbols. Apply this test both to deranged
maps and to maps that may fix symbols. Evaluate crossings anywhere
and separately crossings that remain after the first aligned cell
is dropped. The windows are already exposed and the entry cell's
interpretation is explicitly a model hypothesis.

## Observed crossing

The unique strongest window is the previously registered N1056
alignment W1[60:87) against E2[70:97), at shift +10. It has five
repeat checks. Its only crossing is W1[60]=1 to E2[70]=15.
Adding the full map to the eight N1084 maps joins the previous
80-label component to {1,2}, yielding components of sizes 82
and 1. The largest bucket-size type can hold only 80 labels.
Thus the last-eye drop is excluded for this nine-map policy,
whether or not the first cells of the other eight maps are kept.

When the initial cell of the +10 window is trimmed, the component
sizes are again 80, 2 and 1. The best crossing at an interior
position of any scanned bijection has only three repeat checks.
Allowing fixed points does not raise either maximum. Therefore
no crossing survives a uniform first-cell trim of a map with
four or more repeat checks. The all-trimmed full-permutation
model remains open under this test.

## Verification and scope

The 32 N770 controls use the same bucket and scan, excluding the
preserved E4/W4 +3 diagonal by the existing N1056 convention.
The target maximum is unchanged with that diagonal excluded.
Control maxima range from one to four repeat checks both with
and without the first cell. The bucket was selected from the
original corpus and controls are descriptive comparisons,
not a probability for the historical mechanism.

The independent audit recomputes scan maxima using the longest
compatible suffix at each endpoint, validates every reported
maximizing window from raw cells, and verifies the component
change in both original N1084 policies. All analysis uses
data/corpus.json as the sole target, with 1,036 symbols loaded
and zero-based, header-inclusive, half-open intervals. Exact
hashes and receipts are pinned. The role of entry cells, a
keyed chart and plaintext remain unverified.
