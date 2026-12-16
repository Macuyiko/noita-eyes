# Two possible hidden positions are insufficient

The position meant here is the slot of the previous output relative to the
current origin, before it is removed. It is not the card's identity or
the number of different turns in the table.

Consider an arbitrary common 83-card circle. At each read remove the
previous output, select visible index h in 0..81, restore the card and
turn the origin by any fixed function S(h). Starting phases may differ.
Suppose the positions immediately before and immediately after the selected
reads all belong to a common pair a < l. We do not restrict the positions
at any other time. A singleton set is covered by enlarging it to a pair.

Use 36 selected equal-input hypotheses from the 60 repeat-supported
occurrences. They form 20 groups of reads and involve 84 distinct
post-read times in W1, E2, E4 and W4, counting the predecessors. The
raw coordinates in clip_binary_check.json are zero based, header inclusive,
with body [1,end). The selected subset is retrospective, not claimed
minimum. No language, numbering interpretation or alphabet cap is used.

## Eliminating the positions and the turn table

Write b[i] for the bit selecting the hidden position after read i, so
that the position is a+(l-a)b[i]. Let r be the rank of an eye multiplied
by the inverse of l-a modulo 83. For outputs x then y, subtract the two
physical positions, accounting for the turn after y. This gives

    r[y] - r[x] = S(h)/(l-a) + b[i] - b[i-1]   mod 83.

Division is possible because 83 is prime. Equal inputs have equal adjusted
differences. The bit after a read is constrained as follows.

* If the head is used from only one of the two positions at the selected
  reads, it always leaves the same bit there. The same holds for any head
  whose selected physical index is unchanged by switching positions.
* Otherwise the physical indices are h+1 and h, in that order. A common
  turn sends these neighbors to the two positions. They must be adjacent
  on the circle. When l=a+1 the only such head is h=a, the turn is zero,
  and the bit flips. Two consecutive flips return to the same output.
* For a=0,l=82 every head gives the ordinary unscaled clockwise gap h+1
  regardless of the previous position. E4[68] and W4[71] have the same
  predecessor 26 and are tied but display 79 and 63, so this is impossible.

Thus each tied group either resets the bit to a constant or flips it with
zero adjusted difference. In either case differing incoming bits imply
different gaps for a fixed input. The reduced solver even lets different
groups choose their rules separately. Its exclusion also applies to the
abstract binary model given by the equation with arbitrary fixed increments
for reset inputs and zero increments for flips.

## Checking the contradiction

Eliminate the rank columns of the adjusted equations over the field of
83 elements, as in clip_project.md. Rows left over constrain bits. If
two ranks have identical coefficients on the free rank variables, their
difference is a linear form in bits which must not vanish modulo 83.
clip_binary.py multiplies by a nonzero scalar to shorten each form.
Ignoring any unavailable nonzero tests can only enlarge the search.
For a group assumed to flip, add the zero adjusted difference before
elimination. The five overlapping cases below cover every flag pattern.
The group numbers are keys in the saved groups dictionary.

1. None of groups 4, 8 and 25 flips.
2. Group 25 flips.
3. Group 8 flips.
4. Both groups 4 and 6 flip.
5. Group 4 flips and 6, 8 and 25 do not.

All five are infeasible, with both bit orientations free. The earlier
full test split on one additional group, 27. The audit checks coverage
of the reduced cases exhaustively. No independent UNSAT certificates.

Run the following scripts in order from the repository root using
uv.exe run --no-project --with ortools python -B experiments/NAME.py.

* clip_binary checks the original 60 equalities.
* clip_subset greedily removes groups. A timeout cannot justify removal.
* clip_binary_check selects a spanning tree per remaining group, checks
  the resulting 36 edges, and tests physical controls. The exact edges
  are stored in clip_binary_check.json.

The last script also enumerates all position pairs and heads, checking
all turns that can leave both branches inside the pair. It tests 48
positive physical simulations across all nine panel lengths, at the same
selected coordinates. The true bits and flags are pinned. The controls
check acceptance, not blind recovery. The result is a necessary lower
bound conditional on the selected ties, not evidence that the paperclip
was used. Three positions are not known to suffice.
