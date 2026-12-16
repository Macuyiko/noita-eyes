# The E1/W1 stutter needs more than a fixed multiplier with optional sign flips

Use the N1056 five-copy alignment with the N1071 equal-input hypothesis.
From aligned offset 3 through 15, W1[37:50) and E1[37:50) have identical
outputs while W1[67:80), E2[42:55) and E2[77:90) differ from each other
and the first pair at every tick. E1[36] differs from W1[36]. These
indices are zero-based, header-inclusive and half-open. All data are
previously exposed.

Consider a two-dimensional reversible affine state and a common,
fixed, nonzero linear readout row C with any input-dependent additive
term. Each input may select any invertible affine update, with
linear part A. The aligned inputs are assumed equal across the
five copies. The earlier output mismatch forces distinct E1 and W1
states. Their nonzero difference lies in the one-dimensional kernel
of C throughout the 13-cell agreement, so each of the 12 internal
transitions maps that kernel to itself. Equivalently `C A = r C`
for a nonzero multiplier r. The transition into the agreement cannot
preserve the kernel, since it carries an observable nonzero difference
to a hidden one. In particular the symbol at aligned offset 2 cannot
reoccur at offsets 3 through 14 if symbols select the updates.

## Exact obstruction

Assume the 12 internal multipliers are drawn from `{r, -r}`, with
r fixed but otherwise arbitrary. Across the 13 matched ticks the
three other projected differences are the three initial differences
multiplied by the common accumulated scale. The full observed tuples
repeat after 7, 3 and 4 steps. Since the first two copies always
differ, each interval must have a multiplier product of one. Squaring
the first two returns gives `r^14 = r^6 = 1`, hence `r^2 = 1` in any
field. The case therefore reduces to multipliers +1 and -1. In
characteristic two they coincide.

All 512 sign schedules that satisfy the three return constraints force
two distinct symbols to have the same chart value. Each certificate
gives two paths in the graph of observed symbol differences with
the same start and the same coefficients on the three unknown initial
differences, but different endpoints. Coefficient equality here is an
integer identity valid over any field. All paths were checked edge
by edge against the raw five-copy table. A planted constant-scale
control preserves the same three repeated tuples and passes.

In the constant case alone the obstruction can also be read directly.
The returns force r = 1. The maps from W1's early copy to W1's second
copy and to E2's early copy must then be translations, which commute.
At symbol 19 their two orders instead give 9 and 63.

## Remaining scope

A separate GF(83) test considered the 80 cases `{1,r}` with r neither
1 nor -1. Of 1,280 schedules satisfying the three returns, 650 have
chart collisions certified by the same path method modulo 83, including
the all-identity profile counted in each pair. The other 630 survived
this necessary test. For both groups a bounded
chart search tried 64 sign profiles and 64 non-sign profiles at
N1071's one fixed entry geometry. No chart was found in those probes,
and the constant-scale planted chart was recovered. Different
multipliers and geometries remain open. No full mechanism or plaintext
is recovered by this test.

The exact sign budget was all 4,096 binary profiles before applying
the repeated-tuple constraints. The graph pass for each other pair
used the same budget and constraints. Chart probes used one second
per profile and 16 workers, with a five-second plant. The graph result
is independent of solver outcomes. The receipts pin the corpus and
sources. This is a retrospective local feasibility test.
