# Trigger-reset relaxation sharpens R3 history bounds

For width 27, the Eyes require **at least six distinct trigger
histories by raw 28** and all nine by raw 69, under one normal
stride and a common reset. At width 37 they require **six by raw
46** and all nine by raw 92. The earlier adjacent-repeat graph
only forced six by raw 71 and nine by raw 103.

The new calculation permits each trigger to replace the deck
with any common permutation, provided the label just emitted
stays outside the next read window. This relaxes the requirement
for one fixed trigger permutation. Between triggers the ordinary
rotation remains exact. A transition can end in a shared trigger
only when both panels emit the same label at that column.
Each segment is checked for a matching between observed labels
and permissible origin slots. A dynamic program enumerates
all choices of segment boundaries under this relaxation.

| Histories required | Adjacent repeats alone | Width 27 | Width 37 |
|---:|---:|---:|---:|
| 2 | 7 | 7 | 7 |
| 3 | 16 | 16 | 16 |
| 4 | 27 | 23 | 27 |
| 5 | 46 | 27 | 39 |
| 6 | 71 | 28 | 46 |
| 7 | 85 | 39 | 66 |
| 8 | 97 | 61 | 68 |
| 9 | 103 | 69 | 92 |

For each stride, every failed pair adds an edge forbidding its
panels to share one history past that point. The exact graph coloring
gives a lower bound, and the table takes the weakest such bound over
all admissible strides at each position. Pair schedules are checked
separately. A coloring supplies a sharp bound for the graph, with
no claim that its classes are a feasible joint schedule.

The proposed E1/W1 [1:50) and E4/E5 [1:44) shared shapes
both survive 26 of 31 strides at width 27, and all 11 at
width 37. At width 27 the surviving E1/W1 cases require at
least two shared triggers, and E4/E5 at least one. At width 37
some E1/W1 strides allow a wholly ordinary opening. E4/E5
still needs at least one trigger. Even for a single surviving
stride, E1/W1 admits roughly 1.5–1.9 trillion relaxed schedules.
That is a count in the reset relaxation and does not measure
feasible schedules under one fixed trigger permutation.

Independent calculations reproduce all 1,512 pair and stride
graphs and all 4,326 cumulative coloring checks, including 122
distinct graphs. Literal small-deck enumeration verifies 2,268
tiny shape cases. The four full-size planted opening schedules
are retained. All 1,036 Eyes cells were loaded. Coordinates are
zero-based, header-inclusive and half-open. The result constrains
trigger histories with no plaintext or language assumption.
