# Lower-repetition completions of the late homophone fit

The N1151 repetition minima depended on which completions were searched.
A search directed at repetition found **38 observed meanings with a
largest forced class of 423 cells**, and a different chart with
**37 observed meanings and a longest forced run of 10 cells**.
Both keep every early code requirement and all 88 hypothesized
plaintext ties. The previous endpoint minima were 481 cells and a
15-cell run.

| Selected completion | Observed meanings | Largest class, of 1,000 cells | Longest run |
|---|---:|---:|---:|
| Smallest largest class | 38 | 423 | 22 |
| Middle of the observed trade-off | At least 37 | 428 | 13 |
| Shortest longest run | 37 | 556 | 10 |

These three points are the observed frontier among the returned
completions on the two repetition measures. The smallest largest class
and the shortest run come from different charts. The 22-cell run for
the first chart occurs at W4[80:102); the shortest-run chart reaches
10 at E4[79:89). Each code partition counts only meanings used in the
scored corpus. Additional merges cannot improve either repetition
measure.

The two searches use the same 144 partial charts and the two N1151
endpoints per chart. Each run proposes 20,000 transpositions among
the 25 free ranks. One lane favors lower occupancy and the other
shorter runs, both with a deficit penalty below 37 meanings. The
best feasible chart in each lane is selected by its specified
lexicographic objective. There are 86 and 85 retained charts
respectively. An independent implementation replayed all 288 starting
charts and the 171 feasible endpoints, checked the pinned ranks and
recomputed their meaning partitions. The annealing trajectories were
not independently replayed.

The lower-repetition witnesses settle the earlier numerical minima as
properties of search endpoints. Neither the observed frontier nor the
423-cell figure is a bound over all completions. Every returned chart
still forces a large meaning class, but it is open whether a different
completion can avoid that. The experiment fits exposed ties and makes
no plaintext or language identification.

All 1,036 Eyes cells were loaded and 1,000 were scored at raw [4:n).
Coordinates are zero-based, header-inclusive and half-open. The
corpus, code, prior inputs, and all charts are SHA-256 pinned in
the result and audit receipts.
