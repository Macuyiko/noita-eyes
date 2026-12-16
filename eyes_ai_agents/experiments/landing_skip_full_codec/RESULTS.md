# Full landing-skip recovery needs a way to infer the tied modes

Both planted generating keys pass the exact all-cell model.
With both key and codebook hidden, the 16-worker runs reached
active search and timed out. Supplying the true tied skip modes
alone also timed out in the general solver. A separate algebraic
decomposition with the same mode information recovered both
entire generating rings, both books, and all original input
codes after normalization. Neither method was fit to the Eyes.

| Plant | Unhinted search start | Unhinted wall | Search start with modes | Wall with modes |
| --- | ---: | ---: | ---: | ---: |
| 0 | 8.77 s | 45.849 s | 7.94 s | 25.693 s |
| 1 | 8.96 s | 45.848 s | 8.08 s | 25.705 s |

All four native outcomes are UNKNOWN. Each oracle case supplied
123 literal mode bits and no ranks or book. The two hidden-key
failures kept the Eyes outside the timed solver by the planned
control gate.

## Decomposed completion

The tied mode vector makes the tied rank equations linear.
The first plant has 74 labels in those equations or in the
anchors, with just two free rank coordinates. The second has
73 and all their ranks are fixed. Among active placements that
have distinct ranks, the remaining cells already involving
three active labels sharply constrain the book. Solve those
requirements as 2-SAT, then place the other labels using full
cell constraints as soon as their ranks become known.

| Plant | Cells with three active labels | Rank placements visited | Compatible books tried | Backtracking nodes | Exact recovery |
| --- | ---: | ---: | ---: | ---: | --- |
| 0 | 742 | 4,863 | 1 | 10 | 83 labels and all 42 codes |
| 1 | 760 | 1 | 1 | 11 | 83 labels and all 42 codes |

The separate completion search stopped at its first witness.
It took 0.039 and 0.002 seconds on these two exposed examples.
The independent audit replayed all 1,009 emissions and checked
all ties and supplied modes on each returned key. The search
does not establish uniqueness, a general timing comparison,
or a recovery rate with the mode decisions hidden.

The full control and target models use all 1,036 cells, all
93 hypothesized ties, arbitrary shared ranks, a globally
unambiguous book, and no skip cap. The full model and oracle
diagnostics use zero-based, header-inclusive, half-open
coordinates. Inputs, models, logs and returned keys are hashed.
No Eyes mode vector, ring or plaintext has been recovered.
