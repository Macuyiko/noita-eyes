# Exhaustive affine slopes for the early joint constraints

Keep the early four-copy and short stutter premises from WITNESS_PLAN.
Normalize the rank of shared stutter label 14 to zero and label 51 to
one. The stutter multiplier cannot be one or minus one because its
three-step chain visits three distinct labels. Enumerate all 82^3*80
slopes. For each, use symbolic tree propagation on the largest
component and exact linear elimination for the three free shifts.
Retain every rank-deficient consistent case as unresolved unless it
is independently completed. Reject full-rank solutions when any of the
assigned labels collide, otherwise test exact disjoint placement of the
remaining components using the residual occupied ranks. Stop on a
physical witness or complete the whole slope product. Explicitly audit
the linear domain with small exhaustive fields and check any chart by
direct substitution. All target data were previously exposed.
