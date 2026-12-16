# The start is forced within the existing cycle, not among arbitrary orders

Independently rebuilt from the sole full1036 corpus: the fixed external
successor rule `first(a) = middle(b)+1` is satisfied on eight of the nine
canonical circular links. The only failing link is W4 to E5. Removing that
link uniquely selects this rotation of the existing engine order:

`E5,E1,W1,E2,W2,E3,W3,E4,W4`.

The rule uses only the first two header digits. Third digits do not enter
the selection. Reading those third digits then gives last column300113422;
the supplied BWT convention (primary row0) gives001123243, base5 values
(1,38,73), ASCII+32 display!Fi. Forward BWT returns exactly the last column
and primary row0. Thus N247's externally supplied ordering is now independently
derived under the exact stated rule and canonical-cycle restriction.

If arbitrary panel reorderings are allowed, there are168 valid complete
trails. Their first-item counts are W1:48, W3:60, E5:60. Only one produces
the observed last column and exact!Fi under the unchanged decoding convention.
This reproduces a deterministic conditional enumeration, not a p-value over
the choice of graph, successor equation, order restriction, BWT or rendering.
The exact-output singleton is also constrained by BWT's invertibility; do not
interpret its uniqueness alone as an independent semantic discovery test.

The edge interpretation is `(middle,first-1)` with end-to-start adjacency.
The source's 'unique trail' function searches rotations, not every possible
trail. These scopes must remain distinct. No plaintext or full cipher is
identified; numeric direction labels and the +1 rule remain construction
hypotheses, and the historical discovery/freezing sequence is unverified.

## Verification and source boundary

Producer DFS enumerates all edge trails; checker independently filters all9!
panel permutations. All168 orderings, outputs, single-cycle flags and counts
agree. The valid BWT outputs are independently checked with matrix inversion
and exact forward cyclic tables. Before target, small cyclic/disconnected
edge controls and three supplied BWT fixtures pass. A global bijection of
third-digit labels leaves the trail collection unchanged, as it must. These
are mechanical checks, not statistical negatives or unknown-key recovery.

Initial checker failed because it incorrectly demanded matrix inversion equal
finite LF reconstruction even for invalid non-single-cycle last columns.
Original checker retained as check_before_invalid_cycle_fix.py. Corrected
checker separately validates occurrence-labelled LF outputs for all candidates
and matrix/forward roundtrip on valid cases. Producer, model, result and search
budget unchanged. Fresh checker receiptPASS, bound to current file hashes.

Read-only source snapshots, never imported/executed:
- https://raw.githubusercontent.com/mvelzel/eye-vibe/main/src/eye_mystery/initials.py
- https://raw.githubusercontent.com/mvelzel/eye-vibe/main/src/eye_mystery/marker_bwt.py

Both directHTTP200; exact bytes/hashes in source/receipt.json. Main-branch
snapshots are not authenticated historical commits or creator evidence.
No historical freeze claim is made from current file comments. The linked
country-horizon web retrieval still failed; UNKNOWN rather than absence.

All target data previously exposed. Raw position[0:1] perpanel explicitly
selected, body1027 cells unused; all1036 loaded and hashchecked. Coordinates
zero-based header-inclusive half-open. Full result and input/code/source hashes
in result.json and audit.json. No body, language or key fit.

Commands:
```
uv.exe run --no-project python -X utf8 -B experiments/marker_trail/run.py
uv.exe run --no-project python -X utf8 -B experiments/marker_trail/check.py
```
