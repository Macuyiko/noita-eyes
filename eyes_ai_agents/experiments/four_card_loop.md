# N2166?N2168. Four cards that miss closure by 19

All nine rows of data/corpus.json previously seen. Raw zero-based,
header-inclusive, with common entry at 0 or 1. No language or alphabet
order. None of the input equalities below is an observation.

## N2166. Full replay

For one 83-cycle A, number slots so A(i)=i+1 mod 83. For a triple g
in clockwise order, B(g[i])=A(g[i+sign mod 3]) and B=A elsewhere.
Use an arbitrary shared starting permutation and fixed set of readable
heads. Emit the card at the selected head and update with A or B
according to a fixed bit for that head. Require that the head's card
lands outside the readable set. No restriction on alphabet size.
Require all 60 repeat-supported ties from fresh_clock.ties.

| g | raw0 signs -,+ | raw1 signs -,+ |
| --- | --- | --- |
| 0 1 2 | excluded, excluded | excluded, excluded |
| 0 1 3 | excluded, excluded | excluded, excluded |
| 0 3 7 | open, open | excluded, open |
| 0 11 30 | open, open | excluded, excluded |
| 0 27 55 | open, open | excluded, excluded |

Open means capped. Cadical195 with 100000 conflicts per consecutive
case, 20000 per spread case. Also capped in all four consecutive
cases without ties at 20000. Variables for card identities propagate
through Boolean choices at changed positions. Shared output prefixes
determine identical states by injective reads. Found models checked
by direct replay. All 20 K37 planted keys pass with deck and flags
pinned. This checks encoding, not blind recovery. Control moves the
three 16-cell blocks of raw [49,97) to order 5,3,4 (from 3,4,5)
synchronously and moves the ties with their cells. All 20 controls
excluded at matching budgets. Thus no positive identification.
N2169 corrected the inverse coordinate transport of control ties and reran the controls. Counts above are unchanged. No independent UNSAT certificate check.

## N2167. Short conditional contradiction

| From card | Cell | To card | Cell | Difference t-u |
| --- | --- | --- | --- | ---: |
| 40 | E2[35] | 21 | W1[30] | 5 |
| 21 | W4[93] | 26 | E4[90] | 3 |
| 26 | W1[34] | 67 | W1[64] | -30 |
| 67 | W4[87] | 40 | E4[84] | 3 |

Under an ordinary 83-cycle each equality forces the starting slot of
the second card to be the first plus t-u. The sum -19 cannot close.
This is a compact illustration of a known clock obstruction.

For arbitrary binary rows whose destinations differ on exactly three
slots, use the N1918 contraction into three paths ending at branch
slots. This covers geometries without untouched cycles. N1641 excludes
untouched cycles for the universal guard. The loop itself needs no
guard once a geometry is chosen.

Carry a bitset of possible original positions of card 40 at each slot.
On each edge walk forward t-start steps and back u-start steps via
either row at every step. This passes through a possible common head
and reaches a possible starting slot for the next card. Paths are
independent even in the same panel. Empty diagonal after all four
edges proves impossibility. Nonempty is inconclusive.

Of 3362 geometries, raw0/1 exclude 123/127 on these four ties alone.
Replace the four pairs by the latest copies (add 8, 10, 17, 13 to both
cells respectively). This still excludes 92/95. Both paths to an
equal position can always append the same moves, so using earlier
copies can only shrink this relation. Every edge has at least two
direct ties in the 60. Hence removing any single tie leaves those
92/95 exclusions intact. The copies are not independent replications.
120 small direct set-enumeration cross-checks.

## N2168. Free routing

Permit any permutation of the outgoing paths, independently per card
and step. Only the unordered lengths matter. With three paths 20/21
of 574 length partitions fail early, 16/16 fail late. With four paths
7/7 of 4109 fail early, 4/4 fail late. Thus even arbitrarily many
classes cannot fix these layouts under the stated ties. Example
(9,9,9,56) fails both copies in both frames. For the late tests only
early failures need checking by monotonicity. 36 small checks against
two-row paths including 12 exact two-path comparisons.

Scripts and adjacent JSON with hashes and replay details
- fixed_triple.py and fixed_spread.py via uv run --no-project --with python-sat python -B
- four_card_loop.py and free_routes.py via uv run --no-project python -B


