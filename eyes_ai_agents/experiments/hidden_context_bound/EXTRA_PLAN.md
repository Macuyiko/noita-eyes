# Extra duplicate eyes in a regular group

Repeat N586 after deleting every set of zero, one or two
additional eye labels from the unique-eye map graph. Deleting
an eye allows arbitrarily many contexts for it. Group motions
remain constant on the same four alignments. If no deletion of
size at most k survives, the observed-state bound rises by k+1.
The finite budget is exactly the number of these deletion sets.

Use two independent outcomes. For solvable groups of arbitrary
order, a trivial abelianization or a prime abelianization with
perfect index-prime kernel caps the possible solvable image.
Compare that cap with the largest connected component. For
a particular finite group order equal to the minimum observed
state budget plus k, also apply Lagrange to the abelianization
and subgroup order. Analyze only total orders that are solvable
by their prime factors. A case passing these necessary tests
is unresolved. No code or plaintext fitting.

Cross-check abelianization for all surviving and boundary
cases with determinant minors, and replay retained loop words
on the raw edges. Apply the same deletion sweep with a shuffled
96-state regular noncommuting plant as a soundness control,
requiring every choice to survive at its true group order.
All target inputs and alignments exposed.

For the residual finite orders, apply the group structure.
Orders 95 and 99 are abelian by Sylow counts, so the N584
bounds already exclude them under the corresponding policies.
At order 98 the group has a unique Sylow-7 subgroup of order
49. For the relative subgroup use all divisors of 98 large
enough to contain its largest observed component. If 49 is
possible, its abelianization must have a quotient of order 49.
If 98 is possible, enumerate its index-two maps from the
presentation and test whether any lifted abelianization can
surject onto its abelian order-49 kernel. Replay all exceptional
cases with determinant minors, including rank-deficient cases.
The same check on a shuffled order-98 noncommuting plant
must preserve compatibility for the zero-deletion case.

For the residual order-98 cases, a subgroup of order 49 is
abelian and fails N584's balanced-path bound. An order-98
group has an abelian normal subgroup of order 49 and a
splitting involution. If that involution fixes or inverts
the whole subgroup, N584 or N585 excludes it. The only
other possibility is C7 x C7 with one fixed and one inverted
coordinate. Test this group on the residual deletions by
enumerating all 7^4 assignments per coordinate and sign
choice, reduced by closed-path constraints. Inside one
component, distinct labels of the same parity must have
different coordinate pairs. Record survivors as unresolved.
Replay on the mixed-group plant and on a deliberately
incompatible collision. This is a finite necessary test,
with no fit beyond the registered graph.
