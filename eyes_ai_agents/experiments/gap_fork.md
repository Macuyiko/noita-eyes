# N2155. A shared deck reaches all nine panels, then misses card 5

Raw zero based, half-open. All panels reset at 1. Fix only the two N2152
rows and their 37 colored heads. Assume the N2151/54 weak ties and at
least three distinct gap class words across the four copies. The search
uses necessary projections of those hypotheses, including an unseen
second E2 copy. It does not infer that the ties or gap diversity are true.
All ciphertext was previously exposed. This is a retrospective exclusion.

## From 5957 schedule pairs to 432 joint assignments

* gap_fork.py restores every admissible tied-head choice from N2154 and
  grows E1[25,50) from the common state at 25. No E1/W1 class equality
  imposed. 268 fits, of which 88 use different schedules. Every fit
  replays. 313 planted branches preserve the two stutters by replacing
  eight inputs within class. Each recovers the generated schedule with
  the planted deck still admissible.
* gap_join.py intersects these with the N2154 W1[25,82) paths. Of 13
  shared early assignments, 11 admit a joint matching. Trace E2 backwards
  to raw 3. Follow the other branch through raw 13 inclusive, merging
  shared paths in the prefix tree. Trace raw 2 and 1 backwards. Two of
  11 survive, yielding 14986 class schedules. For each of the two with
  a feasible common opening a synthetic fork passes a pinned replay check.
  721 schedules can extend all panels to at least raw 20 inclusive.
* gap_split.py revisits both survivor families, testing the split early.
  All three panels E4,W4,E5 share raw [1,21). Before choosing their
  three updates at 21, check whether either row can make each required
  card at 22 readable. Enumerate the actual branches. Extend to the
  bounds below. Six of the 14986 opening schedules survive, yielding
  432 joint paths. The original, slower order was stopped. The completed search uses the same slot-domain intersections and matching.
  gap_triple.py is an auxiliary relaxed split test without the other
  extensions and gives 1385 possible early schedules.

The fitted cells are E1[1,65), W1[1,82), E2[1,63), W2/E3/W3[1,21)
and E4/W4/E5[1,25). Each of the 432 paths has a physical 339-read
replay with a single deck. The sample in gap_split.json under examples.end
uses all 37 heads. Paths may admit multiple decks.

## A four-read contradiction after fitting

Among the next cells inspected in each panel, E1[65] alone eliminates
all schedules. It is 5, previously emitted at raw 2, E1[52] and E4[19]
(the last shared by W4 and E5). For each surviving schedule start each
possible slot of 5 at raw 1 and propagate it forward using old-to-new
movements. Keep just the slots readable under the required class at
each earlier occurrence of 5. Even ignoring all other cards its possible
positions just before E1[65] are

| schedules | positions |
| ---: | --- |
| 192 | 56 |
| 160 | 40 or 70 |
| 80 | 60 |

Only 0 through 36 can emit. This verifies the failed matching extension
independently of arbitrary deck completions. It is one correlated test,
not 432 independent predictions. The tail histograms store first failed
indices, with start + 6 denoting survival to the six-read cap.

Run gap_fork.py, gap_join.py, gap_split.py from experiments in that
order from repository root with uv.exe run --no-project --with numpy
python -B. Inputs are N2154 JSON and data/corpus.json. Companion JSON
records hashes, examples and counts. No arbitrary-row, arbitrary-class,
different-header or general binary XGAK exclusion follows.


