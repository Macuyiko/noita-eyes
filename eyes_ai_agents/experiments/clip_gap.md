# N2150. Three affine multipliers cannot explain both repeats

All raw coordinates are zero based. Assume equal inputs for E5[33:99)
and W4[34:67)+[68:101). Also assume that four passages starting at E2
45, E2 80, W1 40 and W1 70 have equal inputs across copies ONLY at
offsets 0,1,2,4,5,7,8,10,11. Offsets 3,6,9 are unconstrained. Finally
assume equal inputs at E2 raw 57 and 92. These short-passage assumptions
follow from the 60 repeat-supported ties, as checked by the script.
All ciphertext was previously seen. The E2[92] mask is retrospective.

A deck reads fixed head h at rank G(h) on one arbitrary 83-card circle.
G is an invertible affine map modulo 83. Update by composing on the right
with the input's map x -> m*x+t, m nonzero. Allow any offset for every
input and any number of inputs. At most three distinct m values. No
no-double requirement, common reset or assumption on input frequencies.
The two West stretches are allowed separate relative maps. This even
drops the restriction on the insertion multiplier. The test does not
apply to arbitrary non-affine shuffles or hiding the last emitted card.

## Measuring a shuffle from a gap

The four rows have the same pattern of repeated ciphertext labels.

    raw start   A  B  C  .  D  C  .  A  D  .  B  E
    E2 45       6 13 64    49 64     6 49    13 16
    E2 80      41 72 57    23 57    41 23    72 42
    W1 40      47 44 48    19 48    47 19    44 26
    W1 70      68 46 17    13 17    68 13    46 67

Letters above name output labels within a row, not plaintext. In each
row take signed rank differences L0=C-A, L1=D-C, L2=D-A and L3=E-B.
Within each block, identical inputs across copies mean that any signed
difference is the entering deck multiplier times a common difference.
From one block to the next the only unshared update is at the gap.
Therefore each of the following four-entry vectors, independently scaled
by a nonzero constant, must fit in the SAME set of allowed multipliers.

    L1/L0       L2/L1       L3/L2

Also (B-A)/L0 must agree across the four copies. The direction of each
difference is chosen consistently across copies and division is modulo 83.

## Exact checks

N2148 enumerated all 28 West-only slope pairs. Use only their forced
37-card core in the normalization rank(5)=0, rank(6)=1. The proof of
those forced ranks is checked in clip_soft.py. Propagate any new rank
through the two West maps, discarding collisions. Choose the rank of 13
to fix the first triple ratio, then 47 to place 48, and 49 to finish
the first three blocks. This enumerates 13297 partial placements.
Exhaust all nonzero scalings of the first two vectors (fix the first
entry to 1 without loss). Zero placements work with two multipliers,
ten with three. Enumerate 16 and 42, propagate, and test the third vector.
One partial placement survives, with 53 fixed labels and West maps
33*x+63 and 35*x+48. The remaining West components can be packed.

E2[55:58) vs E2[90:93) is a final three-input tie. Its first two pairs
13 -> 72 and 16 -> 42 force the third image of 10. Normalized ranks are
41 -> 53 and 77 -> 11, so rank 20 must go to 36. That slot is already
occupied by 31. The actual eye 5 is at rank 0. This proves a necessary
condition fails. The masked partial placement is not a full cipher key.

A second derivation in clip_binary.py, clip_three.py and clip_gap.py
uses d=L2/L0. First and second vectors are d-1 and d/(d-1). With two
multipliers two distinct d values must be complements. Indeed their
respective ratios must be reciprocal since equal ratios would make
the d values equal. With three distinct d values and three multipliers,
the two sets must be proportional. For the ten surviving two-value
cases, enumerate scaled unions of size three and apply the actual E2
triple before the last vector test. Both orders give zero.

Run uv.exe run --no-project python -B experiments/clip_gap_check.py.
The JSON records hashes, placements and 100 two- and 100 three-multiplier
physical controls with shared blocks, free gaps and nonzero differences.
Controls test the invariant, not blind recovery of the West layout.
