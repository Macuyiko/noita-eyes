# Enumerate the 41-code landing-skip books on arbitrary rings

Use N942's global unique-readout landing-skip rule. Test exactly
40 nonzero codes plus zero. Normalize the forced two-way pair by
ranking the first endpoint at 0 and the second at 1. Enumerate all
independent sets of size 40 on the doubling cycle that contain 1
and -1. Each gap is at least two, and the excess gap length is two.
This covers all normalized books, without assuming a glyph-derived
ranking.

For each book, propagate rank domains for all 83 labels and all
1,009 emissions. A directed endpoint pair seen with two distinct
middle labels forces its ordinary difference into the book. If
there is one middle label, either the difference is in the book,
or its half is in the book and the middle rank is the midpoint.
Propagate these finite relations and all-different singletons to
a fixed point. Require a bipartite matching of labels to rank
domains. Reject only upon a proven domain contradiction or lack
of perfect matching. Survival is a necessary-condition result.
No timed complete unknown-ranking search and no plaintext ties.

Use the full Eyes and two deterministic full planted traces with
the same openings and lengths. Use the books with smallest and
largest numbers of antipodal pairs, with lexical tie-break on
sorted codes. Anchor planted labels 17 and 36 at 0 and 1, use
new seeds 943000 and 943001, and guarantee the four N942 anchor
triples by shortest valid input paths in the first four panels.
Check complete physical replays and retain the generating book
in both cases. Freeze before evaluation and independently check
book enumeration and all eliminations. Guard at 90 seconds per
case. Exact inputs, keys and artifacts hashed. All data exposed.
Zero-based, header-inclusive, half-open coordinates.
