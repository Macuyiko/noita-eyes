# N674: complete fixed axis by an exhaustive missing-point split

Conditional model unchanged from N625/626: a common conjugate of AGL(2,9)
on81 labels plus a separate two-position orbit, under the four corrected
trimmed input/read-head word hypotheses. Raw coordinates zero-based,
header-inclusive, half-open; all1036 corpus cells loaded, no language/key fit.
Four windows: E2[39:71]~E2[74:106], E4[57:90]~E5[58:91],
E4[68:102]~W4[71:105], E1[33:50]~W1[33:50], offsets1..L-1 only.

New condition: a nonidentity affine map fixing eight distinct grid points
fixes exactly one full9-point line. Stutter fixes10 observed labels; at least
one exceptional position is among them, so its two-position permutation fixes
both exceptional positions. Therefore stutter has exactly11 fixed labels.
For each invariant exceptional pair from all3403 pairs, grid fixed points
are F minus the pair: either9 (axis fully known) or8 (one missing grid point).
If8, enumerate every grid label outside F and all known moved-edge endpoints
as the ninth point. No true fixed point can be among those endpoints. Add the
forced stutter self-edge(s), restrict maps to grid, recompute inverses, then
run the FROZEN N626 line/parallel transport closure with the full axis as seed.
This is not additional runtime on its prior saturated eight-point seed.

Expected actual23 exceptional pairs and90 exhaustive branches (22 complete-axis,
68 ninth-point choices for pair14/48). No branch selection by plaintext or output.
Falsifier per branch: a forced line with>9 grid labels. Exclude the conditional
family only if EVERY branch has an independently replayed contradiction.
FIXED_POINT is a surviving necessary case, not an embedding/key. UNKNOWN_CAP or
unstarted/timeout cases are not exclusions. No native solver or predictive fit.

Finite budget:20000 proof records per closure,600 wall seconds for actual
case batch checked between cases; keep any unstarted cases UNKNOWN. Controls
first:8 fresh known F9^2 affine partial-map fixtures, alternating shear/order4
rank-one stutters and missing-grid/missing-extra fixed points. Verify true pair/
ninth point occurs in the enumerated partition; apply identical closure cap to
that true branch, require fixed point, replay all collinear/parallel conclusions
against known coordinates. These are soundness fixtures, not statistical nulls
or blind cipher recovery. Existing negative ten-point/intersecting-parallel
checks replay. Independent audit rederives actual maps, pair/case enumeration,
forced self edges, every proof rule and terminal conditions. Hash source/plan/
code/helpers, ledger and baseline verifier. All target data previously exposed;
no untouched evaluation split, language or historical mechanism claim.
