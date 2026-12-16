# One passage premise suffices for the global scalar-wheel obstruction

This reduces the premises of an existing affine obstruction; it is not a
new decoding or evidence that the stutter really has identical plaintext.
No additional passage equality is imposed.

## Observation

In E1/W1 at the same canonical positions:

|Position|E1|W1|
|---|---|---|
|38|21|21|
|39|70|70|
|36|26|20|

The word-only partial bijection on [34:50) has 13 domain labels,
ten fixed and three changed images. Including the preceding entry cell
at position 33 gives 14 domain labels, ten fixed and four changed images.
These counts use distinct map entries, not sixteen/seventeen independent
observations.

## Conditional consequence

Assume this passage pair uses the same operations and readout heads, and
that its constant relative label action lies in one conjugate of a
**single scalar-affine action on the complete 83-label carrier**. For
example, ordinary fixed-position permutation/emit-top with affine position
permutations on F83 has this property under one common initial chart.
Use the preceding entry cell when interpreting its common operation word.

A scalar-affine action has form x -> a*x+b. If it fixes distinct coordinates
u and v, subtracting the two equations gives (a-1)*(u-v)=0, hence a=1 and
b=0 in a field. It then cannot change another coordinate. Arbitrary
bijective label naming does not alter the fixed-point contradiction.

Thus **this one passage hypothesis alone** contradicts that global
scalar-wheel model. The other E2/E4/E5/W4 passage identities, the derived
68-label component, a common physical reset, plaintext alphabet size, and
the external classification of prime-degree groups are not needed for
this particular implication. This is a simpler scope than the joint
large-orbit argument in N306, not a retraction of its different scope.

An exhaustive F83 check finds 82 nonidentity affine translations with zero
fixed points, 6723 other affine permutations with one, and one identity
with 83. The separate checker verifies all 6806 assignments of distinct
coordinates to the two fixed labels. These checks illustrate the proof;
the field argument is the chart-independent certificate.

The conclusion does **not** exclude multiple scalar orbits (the unchanged
and changed labels may occupy different orbits), higher-dimensional affine
actions, arbitrary shuffles, hidden-state models, or differing input/head
sequences in this passage. It supplies no actual group, key or plaintext.

## Constructive scope check

After seeing the certificate, we also constructed a completion matching
the entire word-only partial map. Start with the identity image array and
swap its entries at these positions, in order:

    (51,26), (26,20), (65,54)

The resulting permutation has cycles (51 26 20) and (65 54), and fixes
the other 78 labels. It satisfies every observed pair in [34:50).
One additional swap (40,25) satisfies the entry-inclusive trace too.
Both complete permutations and inverse replays are saved and checked.

This is a retrospective compatibility construction, not a recovered
historical shuffle. Unobserved entries were chosen for convenience;
the actual relative action could move many more labels. Its purpose is
to show concretely why rejecting the affine wheel does not imply a
complicated mechanism. No cipher update, plaintext or decoder follows
from this relative-map completion alone.

All 1036 corpus cells loaded; no substituted fixture. Positions zero-based,
header-inclusive; intervals half-open. All data previously exposed. No
stochastic search, fitting budget, independent replication or significance
claim. Input/plan/producer hashes in result.json; independent checker PASS.
