# A tracked hidden coordinate restores full tie compatibility

With the direction chart (0,1,3,2,4), initialize the hidden
coordinate to zero at the common eye at raw 1. Add one plus
the third digit of the current eye modulo five before the
next step. This single tracker works for every full Caboose
gap choice with both N577 entry conventions. Its body
assignments pass observed input uniqueness after the required
class merges and the invertible affine extension test for
each merged class. For full ties it uses 741 input classes
before any further merging, with a separate affine map
allowed per class. This is a partial decoder over raw 2
onward, with no compact input alphabet or total key.

The exact shared-reset screen tests all five factors and
157 weight vectors for each chart, after removing the
affine gauge. For full ties at gaps 11/11, 723 combinations
pass transition consistency. The same control counts range
from zero to 861. For each full-gap case, eleven of twelve
audited representatives pass input-class merging in both
entry conventions. The screened population is not all
certified as uniquely decodable. The free-reset check
found 24 witnesses out of 60 chart/factor/policy cases
under repeat-only ties. These use the same three charts
as the previous arbitrary-hidden-state realization.

The first plant failed an exhaustive invertibility check
and was repaired before target runs. A full per-survivor
audit was interrupted after more than two minutes of CPU
time. The rerun retained the exact enumeration and audited
the first witness for each chart and factor, plus the
known plant key. Both shared and free-reset positive
checks passed. All 1036 corpus cells loaded, all alignments
already exposed. Exact coordinate and hash receipts are
in tracker.json and free_tracker.json.
