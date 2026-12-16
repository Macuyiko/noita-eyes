# The hidden previous card on a five-step rotation clock

Use all nine raw[1,end) panels. Coordinates are zero based and header
inclusive. At raw 1 the hidden card is the panel header. At later reads
it is the immediately preceding output. There is one common 83-ring and
one common sequence of five rotations repeated in order. The input is a
fixed zero-based index into the 82 visible cards from the current origin.
The 60 equal-input hypotheses are the repeat-supported positions of
H1, H3, H5, W1S and H6 from fresh_clock.py. There are no language,
alphabet order or contiguous-index restrictions. All data were exposed.

## Reducing 83^5 schedules to 2704

Write the origin at raw t as s*t + q[t mod 5] modulo 83, with q[0]=0
by choice of rank origin. The net turn is 5s. Division by five is
invertible, including when the net turn is zero. Define D[i] as the turn
over three steps starting at phase i. Their sum is 15s.

Equal visible indices mean that physical relative ranks differ by at
most one. In H3 a repeated pair of card names at two phases therefore
forces their D values within two circular steps. The repeated pairs
link phase pairs 3/1, 4/0, 0/3, 3/2 and 4/2. Enumerate differences on
a spanning tree and check the remaining edge. For each s, the sum fixes
D[0]. A second implementation recovers each rotation from two three-step
turns minus one full turn.

The tied path 26 to 21 to 40 to 67 has displacements D[i], 5s, D[j]
within one each, where i is 0 or 4 and j is 2 or 4. The direct 26 to 67
edge is within one of 30s. Thus D[i]+D[j] must lie within four of 25s.
2865 schedules pass. Enumerate relative placements of every connected
group of tied cards, allowing the one-slot error at each edge and
requiring distinct ranks. 2704 schedules have a shape for every group.
Passing this filter does not establish a physical fit.

## Physical predecessor and sparse inputs

For every placement of a group and every occurrence of its labels, let
v be the relative rank of the card, and p that of its predecessor.
The required index is v - [p < v]. For two tied reads of unequal ranks
the two comparisons are forced. For equal ranks the comparisons must
agree. Intersect the resulting possible positions of each predecessor.
When both predecessors are in another group, also require a compatible
placement there. Check those comparisons exactly when both groups are
placed. Cross-group reads with known predecessors force actual indices.

With unresolved predecessors the possible indices are adjacent.
After removing demands met by forced indices, the remaining edges form
paths. A path of L edges needs ceil(L/2) more indices. The native solver
counts alternating edges starting at each run's first edge and prunes
when the sum exceeds 37. The search ignores some correlations, including
untied cards outside the selected groups. This only relaxes the problem.
An exhausted failure excludes a physical fit. A pass would require replay.

Reflection replaces each rank r by 82-r and negates every turn. Physical
relative ranks reverse, and deleting the predecessor reverses the visible
list too. Each used index i becomes 81-i. All 2704 schedules pair off.

## Coverage and checks

The initial three-group projection in clip_five_scan was exploratory only.
The four-group link run excluded 556 schedules. Of the 1074 remaining
mirror pairs, the seven-group run excluded 1049 and a higher cap resolved
all 25 remaining. The opposite run independently covered the full 1352
representatives with s>41, without relying on four-group outcomes. It
used the same native search. There are no remaining caps. The independent
schedule enumeration and differently ordered shape recursion are in
clip_opposite.py. No external machine-checked UNSAT certificates.

clip_check.py compares 5000 path covers with dynamic programming. It
replays the earlier 75-index witness after translating its raw1 origin
and tests 32 synthetic 37-index instances with the same panel lengths
and component sizes, including reflections. Relative shapes are provided
for these controls, and their translations are searched. Synthetic
equalities are selected from equal inputs and padded by duplicates.
This checks acceptance, not blind recovery or statistical significance.

## Reproduction

From the repository root in PowerShell, with fresh_clock.py and
fresh_inputs.py in experiments, run

    foreach ($n in 'five','link') {
        uv.exe run --no-project --with ziglang python -m ziglang cc -O3 -march=native -shared "experiments/clip_$n.c" -o "$env:TEMP\clip$n.dll"
    }
    foreach ($n in 'five','five_scan','link','joint','rest','opposite','check') {
        uv.exe run --no-project python -B "experiments/clip_$n.py"
    }

See clip_check.json for hashes. This proves a conditional lower bound
of 38. The N2066 upper example uses 75. Five input-dependent rotations,
different initial phases, other hidden-card rules and weaker alignments
remain separate questions.
