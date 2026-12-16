# Exact vertex-name symmetry removal

The original gate failed at its first fresh plant (UNKNOWN10s), and its
target fits remain unrun in result.json. A source of redundant search is
still eleven-factorial vertex naming after fixing one edge. In a fixed
order of eye labels, name vertices in order of first appearance. Within
each unordered edge the earlier name comes first. Every endpoint labeling
has this representative, and all relative permutations are conjugated by
the same renaming. This changes representation, not the model or budget.

Use main-component labels first then the remaining labels. For an active
edge, its first endpoint is at most the previous largest name plus one;
its second endpoint is at most the largest name after the first plus one.
Inactive eyes introduce no name. Verify12 tiny examples against the
same exhaustive oracle; then use three fresh seeds612100..612102, same
partial-map sizes, same ten-second budget, stop on first gate failure.
Only if all pass run the unchanged main and full target models. Retain
original failed gate and exact code/result hashes. No performance claim
from comparing different plant seeds, no post-failure parameter changes.
