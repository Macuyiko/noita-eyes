# Forced latent-code differences in relative feedback

**The E1/W1 stutter needs exactly one latent-code disagreement at a
known position.** For step-ratio feedback, that position is raw 38.
For last-three-distinct projective feedback, it is raw 39. This holds
when comparing `E1[34:50)` and `W1[34:50)` from the first positions
with a fully internal frame. Explicit arbitrary charts attain the bound
for each rule. Every chart in the tested 443-chart atlas has at least
two disagreements in either rule.

| Comparison | Minimum forced by chart-independent tests, ratio / projective | Fewest across 443 fixed charts, ratio / projective |
|---|---:|---:|
| Six comparisons among four 23-cell early copies | 0 / 0 in each | 18 / 16–17 |
| E1/W1 early stutter | 1 / 1, both sharp | 2 / 2 |
| E1 against the other three early copies | 0 / 0 in each | 11–12 / 9–10 |
| Three comparisons in the 30-cell late triangle | 0 / 0 in each | 24–25 / 24 |
| W4/E5 pre-junction flank | 0 / 0 | 28 / 26 |
| E4[46:98) and E5[47:99), uninterrupted offset across junction | 2 / 2 | 45 / 46 |

For the final row, each rule forces at least one disagreement ending
before raw E4[69] and at least one at or after that position. Adjacent
intervals `[48:69)` and `[69:91)` give the ratio certificate. The
projective certificate starts at `[49:69)` and has the same second
interval. The early and late copy windows were selected in N1056.
The final row also includes the junction conflict identified in N1132.
The pairs overlap and their disagreement counts should not be added.

## Why this holds across arbitrary charts

An affine transformation is determined by the ranks of two distinct
symbols and their partners. Matching the next step ratio forces it to
send the output to its partner too. This propagates along a run of
equal codes. For projective feedback, three distinct ranks determine
the projectivity, and the next cross ratio fixes the next image,
including when the output returns to the third prior distinct symbol.
At the E1/W1 stutter, the ratio frame and its output at raw 38 demand
two fixed symbols and one moved symbol. At raw 39 the projective
case demands three fixed and one moved. A nonidentity affine map has
at most one finite fixed point. A nonidentity projectivity has at most
two fixed points since its fixed-point equation is quadratic in
homogeneous coordinates.

The interval scan adds necessary tests for partial bijectivity and
orbit lengths. For a nonidentity projectivity, an iterate short of
its order has the same fixed points as the generator. A matrix with
distinct eigenlines has the same eigenlines under every nonscalar
power; a matrix with a single eigenline becomes scalar first at
characteristic 83. Thus each nonfixed point has the full orbit
length. With two fixed points the eigenvalue ratio is in the base
field and its order divides 82. With no fixed points, conjugation
exchanges the eigenvalues, so the ratio has order dividing 84.
The affine signatures follow by counting infinity as fixed. Every
disjoint impossible interval requires a separate code disagreement.
A zero bound means these tests supply no obstruction on that window.

The affine stutter witness doubles ranks at the first three paired
columns and fixes the shared 14. The projective witness uses
`x -> 2*x/(x+1)` to match the first five columns, including the
fixed ranks of 14 and 21. Both complete the chart bijectively and
attain just the single forced difference. These retrospectively
constructed witnesses certify tightness in this window only.

If two windows encode the same plaintext, then a forced disagreement
requires multiple possible latent codes for at least one character
or a context-dependent interpretation. In particular an injective
code-to-character table cannot make either the stutter or the full
cross-junction comparison identical plaintext under these two rules.
The ciphertext alignments themselves do not establish that premise.

The audit checked 16,639 intervals with a separate optimization
algorithm and replayed 13,308 chart comparisons, including eight
equal-code controls, their one-cell perturbations, and the two exact
stutter witnesses. All 1,036 Eyes cells were loaded. Positions are
zero-based, header-inclusive and half-open. The analysis uses
previously exposed windows and no source text. Input hashes, full
chart results, and witness charts are recorded in the JSON files.
