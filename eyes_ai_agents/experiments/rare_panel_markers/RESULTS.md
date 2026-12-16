# Low counts account for much of the 0 and 27 pattern

In the complete 1,036-cell corpus, 0 occurs six times and 27 three
times. Each occurrence of a given label is in a different panel.
Only these two labels have that property. One of the three 27s is
E4's first stored cell, so the body contains two. The six zeroes
are E1[32], W1[32], E2[78], E3[128], W3[77], and W4[43].
The three 27s are E4[0], W4[35], and E5[33]. No occurrence is the
last stored cell of its panel.

| View | 0 at most once | 27 at most once | Both |
|---|---:|---:|---:|
| All 1,036 cells | 11.402% | 68.957% | 7.862% |
| Body only | 11.402% | 88.896% | 10.135% |

These are exact reference probabilities under an explicit placement
model. It holds the observed counts, panel lengths, literal shared
body openings and any included first cells fixed. In the remaining
positions, the tracked labels are placed uniformly with neither overlap
nor adjacent copies of the same label. Other labels are anonymous.
The reference preserves the openings but can change longer-range
matches, including agreements after the first divergence. The other three
labels with six occurrences, 7, 12 and 53, have the same individual
reference probability as 0. Each repeats within at least one actual panel.
There is no other label with 27's observed frequency.

The rare labels were selected retrospectively. The table is a scale for
judging the observed pattern and does not assign odds to a delimiter
hypothesis. In particular, the literal hypothesis that these symbols
mark the end of the stored reading fails for all nine occurrences.
A cyclic-cut hypothesis would need an additional prediction.

Exact tail counts were checked on 192 small fixtures, and the joint
counts were independently reproduced by inclusion-exclusion. Full
integer counts, exact fractions, raw zero-based coordinates and input
hashes are stored with the experiment. The puzzle remains unsolved.
