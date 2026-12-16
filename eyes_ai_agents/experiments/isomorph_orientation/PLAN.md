# Does the repeat signal pick a reading direction?

Compare the canonical forward reading with one window read
backward. Search every pair of raw window starts and every
valid span. Same-panel windows must be disjoint in both
orientations, preventing a reversed window from matching
its own cells. Use the N234 score, length minus the number
of distinct labels, with length as the tiebreaker. Primary
search requires every aligned eye to differ. Secondary
search allows fixed points but requires at least one
difference. Freeze the existing N233 and N234 controls
before evaluation. Both sets preserve panel counts,
directed bigrams, repeated four-eye motifs and copied paths.
Use the same two orientations and both scores on every
control. The joint maximum accounts descriptively for
looking in two orientations.

Run one exhaustive search per dataset and orientation,
and repeat independently using previous-occurrence distances
instead of explicit eye bijections. Replay every reported
maximum from raw coordinates. A reversed-copy plant and
a forward-copy plant must recover the known complete pattern.
Check a same-panel overlap negative separately. All target
data, forward isomorphs and control corpora were previously
exposed. This is a retrospective orientation check.
