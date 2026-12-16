# Exact step-ratio chart completion from 24 supplied ranks

The exact search uniquely completed both synthetic arbitrary charts with just
24 supplied ranks, including the two affine anchors. Each of the six supplied
label sets at that size recovered the other 59 ranks. The source characters
were supplied and the initial ranks came from the generating chart.

For every assigned triple, its step ratio fixes an entry of the shared
code-to-character table. Two distinct characters assigned to a code reject
the partial chart immediately. For each unassigned label, a trial rank must
also keep all triples it would finish consistent with that table and with
each other. Every surviving full chart is explicitly checked. Search branches
on the label with the fewest viable ranks and considers every such rank. Each
uniqueness result follows from exhausting the tree within the preset cap.

| Supplied ranks | Unique completions | Search nodes across six cases | Rank options removed at the root | False partial keys rejected at the root |
|---:|---:|---:|---:|---:|
| 24 | 6/6 | 88–11,383 | 24–35% | 18/24 |
| 32 | 6/6 | 52–53 | 59–73% | 24/24 |
| 40 | 6/6 | 44 | 86–94% | 24/24 |
| 48 | 6/6 | 36 | 95–97% | 24/24 |

Root reductions compare with allowing every unused rank at every open label.
Each false partial key permutes ranks among the same pinned labels, and all
90 rejected partial keys had direct table conflicts. The six open decoys
were tested only at the root. Completion depends on which ranks are supplied,
as the spread at 24 ranks shows. The tested minimum is an upper bound on how
many hints were needed in these cases.

The frozen training table decoded 226/226 reserve characters on the first
control. On the second it decoded 222/222 covered characters, with 222/226
coverage. This separates accuracy from the two codes absent in training.
The independent audit rebuilt all 120 root results by literal substitution,
exhaustively checked 1,920 possible completions of 16 five-hole instances,
and replayed all 24 recovered charts.

The target shape uses all 1,036 Eyes symbols. Both controls come from
the exposed N1145 fixtures. Training is raw `[4:n)` in the first seven panels.
W4 and E5 are reserved from fitting. Coordinates are zero-based,
header-inclusive and half-open. Source, code, chart, and table hashes are
recorded in `result.json` and `audit.json`.

This replaces a large local-search initialization with a smaller exact
completion problem when a credible source and partial chart are available.
The experiment supplies no method for identifying those ranks in the Eyes and
scores no Eyes candidate.
