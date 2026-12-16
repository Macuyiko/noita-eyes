# Local repair of arbitrary step-ratio rank charts

The profiled homophone score recovered both synthetic rank charts from every
tested start with up to 32 wrong ranks. It recovered neither chart from any
random start. This establishes a local repair capability when substantial rank
information is already available.

For raw triples `a,b,c`, use the ratio of consecutive rank gaps modulo 83.
For each trial chart, assign each code its most frequent known training
character. The sum of the per-code counts is the exact maximum agreement over
all static code-to-character tables. Each distinct tuple and source character
contributes once. Two anchor ranks remove the affine ambiguity.

The controls are the previously inspected N1142 ratio plant and a fresh
arbitrary-chart plant of the same nine-panel shape. Both supply the source
characters in raw `[4:n)` of the first seven panels. W4 and E5 are reserved
from fitting. The source plaintext and generating charts are synthetic; the
target shape comes from the full 1,036-symbol Eyes corpus.

| Control | Exact blind charts | Best blind training agreement | Best-fit chart ranks correct | Best-fit reserve |
|---|---:|---:|---:|---:|
| N1142 plant | 0/16 | 339/773 | 3/83 | 34/226 |
| Fresh plant | 0/16 | 318/774 | 3/83 | 21/226 |

The blind search used 250,000 transposition proposals per start, eight million
in all. The two correct anchors count toward the three correct ranks in each
best fit. The best chart was selected on training agreement alone.

| Privileged initialization | Exact charts, both plants |
|---|---:|
| 1, 2, 4, 8 or 16 disjoint swaps | 40/40 |
| One 32-rank cycle | 8/8 |
| One 48-rank cycle | 0/8 |

The eight failed cycle starts ended with 24 to 33 correct ranks and 25 to 46
reserve hits. An independent scorer rebuilt all 25,920 single-swap neighbors
of those endpoints from scratch. None improved agreement. The audit also
recomputed scores, reserve hits and key hashes for 90 chart records and replayed
625 accepted transpositions. The tested initializations are a finite diagnostic,
so the largest successful perturbation gives no guarantee for other charts.

The correct first chart assigns all 226 reserve characters from the frozen
training table. The correct fresh chart assigns 222. Its codes 10 and 29 first
appear in the reserve, accounting for all four missing characters. Thus the
original full-reserve gate was unattainable on this fresh fixture under
training-only table estimation. The separate blind exact-chart check also failed
on both controls. No Eyes chart or source offset was scored. Future recovery
checks should freeze the table and measure accuracy and coverage separately.

Coordinates are zero-based, header-inclusive and half-open. SHA-256 receipts
for the full input, fixture source, code, charts and inferred tables are in
`result.json`. The perturbation run and independent audit pin the earlier
result and their own code in `cycles.json` and `audit.json`.
