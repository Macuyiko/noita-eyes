# The 100- and 120-point affine orbits

Assume the selected passage maps extend to affine permutations in
three-dimensional space over F5 using one arbitrary injective chart.
The full 1,036-cell corpus is the sole target. All spans are exposed,
zero-based, header-inclusive and half-open. The tests below are
necessary conditions on the model under those passage assumptions.

## Counting the missing points

An orbit O and its complement B in the 125-point grid are both invariant.
If n_i counts affine flats meeting B in i points, then the totals
of flats, incidences with B and pairs from B determine three moments
of n_i. There are 775 lines and 155 planes. Every point is on 31
lines and 31 planes. A pair determines one line and lies in six
planes. For flats of size m, (m-i)n_i must also be divisible by
the size of O because every point of O lies on the same number
of flats of this intersection type. We enumerate every nonnegative
inventory satisfying these conditions.

## A 120-point orbit fails with or without trimming

For five missing points the only line inventory is
(624,150,0,0,0,1), so B is a full affine line. Quotient by its
direction and take the coset B as the origin. The induced maps
are invertible linear maps of a two-dimensional space. Its
nonzero vectors lie in six rays, meaning the six one-dimensional
subspaces with their origins removed. Each ray lifts to exactly
20 points of O. All passage maps must transport ray equality.

The first eight maps force labels 0, 3, 5, 8, 11, 16 and 18 to
belong to different rays. If any two belonged to the same ray,
transporting that equality through the observed pairs and taking
transitive closure would identify more than 20 labels. All 21
certificates hold under either policy. The W1/E2 +10 bridge is
unnecessary.

## A 100-point orbit fails with the full stutter

The plane inventory has exactly three possibilities. Only
nonzero counts are listed.

| Intersection sizes | Number of planes at those sizes |
|---|---|
| 0, 5, 25 | 4, 150, 1 |
| 1, 5, 6 | 25, 30, 100 |
| 4, 5, 9 | 100, 30, 25 |

The first inventory makes B an invariant plane. Its four other
parallel planes are the fibers of an invariant equivalence, with
25 points per fiber. H1, H3, H5 and the stutter force labels
0, 23, 26, 30 and 42 into five distinct fibers, using ten
overflow certificates in either policy.

In the other inventories, the stutter S fixes ten observed labels
and moves others, so its fixed set is an affine plane P. With a
fixed point as origin, S has the form I+v*l for a nonzero vector v
and a nonzero linear form l. On v its eigenvalue is one of 1, 2,
3 or 4 in F5. The full stutter contains 51 to 26 to 20, ruling out
order two and hence eigenvalue 4. Eigenvalue 1 gives order five,
with moving cycles that fill lines parallel to v. Eigenvalues 2
and 3 give order four, with moving cycles occupying four points
on lines parallel to v and transverse to P.

Write i for the number of missing points in P. All 25-i missing
points outside P occur in whole moving cycles. Order five forces
i=5 in both inventories. Any two of the four resulting parallel
lines lie in a plane with at least ten missing points, over either
maximum. Order four also exceeds the first nonplanar maximum
of six by taking two parallel cycles in one plane.

For order four with a maximum of nine, i is 5 or 9. Project along
v to P, write A for the k=(25-i)/4 centers of the missing cycles,
and C for the i missing points in P. A line in P lifts to a plane
with 4 times the number of its A points plus the number of its
C points. Thus no three centers are collinear, and a line
avoiding A needs at least four points of C. There are
30 - 6k + binomial(k,2) lines avoiding A. A point of C lies on at
most 6 - ceiling(k/2) such lines, since each line through it
contains at most two centers. The required and available
incidences are at least 40 versus at most 15 for i=5, and at least
48 versus at most 36 for i=9. Both are impossible.

Trimming the first stutter cell drops 51 to 26. The nonplanar
100-point case then requires an involution under these tests and
remains unresolved. Two physical controls are the complements
of the graphs z=x^2-2y^2 and z=xy. Both exhibit the corresponding
plane inventory, transitive affine generators and an involution
fixing a plane. They are geometric controls with known generators.

## Scope and audit

The eight-map hypothesis connects 80 observed labels. The
untrimmed ninth map, including W1[60] to E2[70], raises that to 82.
Under all nine full maps, the N1088 orbit census and the new
exclusions leave only sizes 124 and 125, requiring at least 41
unseen symbols among the 125 possible grid points. Without that
bridge the separate size-80 case from N1088 still depends on its
fixed-origin premise. If the stutter is trimmed, size 100 remains
open as described above. No chart has been found for the
surviving cases.

The exact budget was both incidence inventories and two
entry policies over the recorded span sets. The independent
audit counts inventories in the opposite order, reconstructs
the maps from the raw corpus, checks all 62 overflow certificates
with graph connectivity, and replays known affine generators
on all 125 points for four geometric controls. There is no
held-out corpus split or fitted key. Input and code hashes are
in result.json and audit.json.
