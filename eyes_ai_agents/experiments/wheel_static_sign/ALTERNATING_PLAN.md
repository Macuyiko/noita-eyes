# Exact local tests for an alternating direction table

At each legal maximum width S from 21 through 40, test both alternating
direction tables, identifying reflected tables when appropriate. If an
alternating rule fits a smaller width it also fits at its maximum width
by continuing the alternating table. Test both header framings.

Use every 12-cell window with overlapping first-to-last repeat intervals
for two distinct ciphertext labels, deduplicated by equality pattern.
The entering wheel order and wheel phase are arbitrary for each window.
For every possible direction word through the window, intersect each
label's chart positions under the fixed read-slot directions. Require
distinct ranks at the end. Save a literal witness for any passing window.
Complete all such finite paths with no wall or node caps. An infeasible
window rules out that step and table for the full-corpus model. A different
local key may fit each passing window.

Generate both a width-27 and a width-37 alternating physical control
with target prefix branching in each framing. Run all their selected
windows and independently replay the physical controls and returned
local keys. Check representative infeasible windows by nonrecursive
sign-word enumeration. All target data were previously exposed.
