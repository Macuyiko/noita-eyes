# Read heads, edits and one fixed deck clock

A fixed rotation with 36 input head codes and two different
starting decks exactly reproduces E1 and W1. The two
abstract code strings have edit distance exactly seven.
Every alignment with at most six edits is impossible when
one fixed update is used, even if it is a permutation
other than a rotation and the two entry decks are arbitrary.
For E4/W4, every fixed-update alignment with up to eight
edits is impossible under the same model.

The 36-head construction is a fitted two-panel witness. Its
head codes have no identified meaning. The head count is a
feasible value, with no minimality claim. The other panels,
one common entry deck and a language assignment are outside
this witness.

## Edit bounds with variable heads

Each code chooses a fixed read head and update permutation.
A substituted or unpaired cell supplies no equal-head
observation. A cap on a substitution refers to the difference
between the two selected position permutations. A cap on a
one-sided edit refers to the lone permutation's support.

| Model condition | E1/W1 minimum | E4/W4 minimum |
| --- | ---: | ---: |
| Unrestricted output-only edit relaxation | 6 | 7 |
| Substitution changes 0, at most 2, or at most 4 positions, with unrestricted indels | 6 | 7 |
| Every edit changes at most 2 positions | 8 | 9 |
| Every edit changes at most 4 positions | 7 | 8 |
| Every edit changes at most 8 positions | 6 | 7 |
| One identical permutation at all steps | **7 exactly in raw 0** | **At least 9** |

The first five rows give exact minima of a pairwise
relaxation. Neighbouring equal runs can use any compatible
extensions of their partial label maps. The result leaves
open whether all choices can be made simultaneously for
the middle runs. The values agree under both starting
positions. The fixed-update lower bounds also agree under
both starts, with the physical E1/W1 construction tested
at raw 0.

## Why the fixed update adds a constraint

With a single step permutation, the relative label map at
aligned offset `d = j-i` has the form `g^d F0`, where
`g` is a permutation conjugate to the shared clock. A
substitution can change the two read heads while leaving
`d` and the relative map unchanged. Insertions and
deletions change the power by one. An alignment must use
one set of powers across the whole pair.

Two necessary tests give the same result on all minimum
E1/W1 alignments. One links output labels appearing at
different offsets with the same left label. The other
includes both sides as vertices of a bipartite graph, and
rules out entire subtrees when their prefix cannot embed
in any clock cycle. The slower direct E4/W4 enumeration
was capped at 200,000 alignments per framing. The prefix
test covered all E4/W4 alignments at both budgets.

| Pair and raw start | Edits | Paths covered | Passed necessary tests |
| --- | ---: | ---: | ---: |
| E1/W1, 0 | 6 | 3,594 | 0 |
| E1/W1, 1 | 6 | 3,594 | 0 |
| E1/W1, 0 | 7 | 2,653,626 | 282 |
| E1/W1, 1 | 7 | 2,650,032 | 282 |
| E4/W4, 0 | 7 | 1,963,520 | 0 |
| E4/W4, 1 | 7 | 1,963,520 | 0 |
| E4/W4, 0 | 8 | 894,075,710 | 0 |
| E4/W4, 1 | 8 | 891,744,030 | 0 |

The first seven-edit 83-cycle candidate in raw 0 was
frozen and tested by exact chart completion. CP-SAT
found feasible charts at all four tested limits. The
witness with at most 37 available heads uses 36, and the
audit independently replayed all 202 outputs. The other
281 alignments per framing were not completed.

## Validation

All 1,036 corpus cells were loaded and previously exposed.
The search used both complete selected pairs without
preassigned plaintext correspondences. Saved path positions
are zero-based consumed counts relative to the reset. Add
the reset offset for header-inclusive raw coordinates.
The audit recounts optimal and one-extra-edit paths using
previous occurrences, checks all 28 minima on reversed
graphs, and replays the physical plants and clock lifts.
The receipts include the hashes of the tested corpus,
sources, selected path, and chart keys.

```text
uv run --no-project python -B experiments/relative_edit_paths/run.py
uv run --no-project python -B experiments/relative_edit_paths/clock_paths.py
uv run --no-project python -B experiments/relative_edit_paths/clock_proof.py
uv run --no-project python -B experiments/relative_edit_paths/slack.py
uv run --no-project --with ortools==9.15.6755 python -B experiments/relative_edit_paths/lift.py
uv run --no-project python -B experiments/relative_edit_paths/audit.py
```
