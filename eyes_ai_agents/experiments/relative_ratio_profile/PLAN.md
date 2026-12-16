# Profile the homophonic table out of a step-ratio chart search

For any proposed rank permutation, assign each decoded code
the most frequent source character among its training
occurrences. This gives its exact best agreement over every
static homophonic table, with no table prior. Count each distinct
raw tuple and supplied source character once. Fix the two affine
anchor ranks. Score moves by changing only the tuples affected
by the proposed rank swap.

Use the N1142 arbitrary-chart plant and one new arbitrary-chart
plant of matching shape, with their source characters supplied.
Fit raw [4:n) of the first seven panels and freeze the rank chart
and majority table before W4/E5. Test 16 random starts of 250,000
proposals each per case. The schedule and seeds are fixed in
code. Only a blind recovery of the exact chart and all reserve
characters on both plants authorizes a fit of the eight frozen
N1142 ratio offsets.

Separately diagnose the local basin with four fixed charts
at each of one, two, four, eight and sixteen disjoint swaps
from each generating chart. These are privileged starts. Use
deterministic steepest ascent with an exact full neighborhood
and a 64-improvement cap. They do not contribute to the blind
gate. This tests a different objective and optimizer from the
earlier gap-log solver. Lack of recovery is not an exclusion.
