# Two-tap visible-state feedback with an unknown alphabet order

For every cell with two preceding reads define
u[t] = q[c[t]] - a*q[c[t-1]] - b*q[c[t-2]] modulo 83.
The key q is an arbitrary permutation of the 83 labels,
and a,b are shared unknown scalars. This decoder is
reversible given the first two values. Treat declared
Caboose columns and registered windows as conditional
equal-input ties. Use actual preceding cells, including
the skipped W1 cells. Test both Caboose gaps alone,
the registered windows alone, and each gap combined
with the registered windows. Leave skipped reads untied.

Enumerate all 6,889 coefficient pairs. Eliminate any
case in which linear equalities force two q labels
equal. Extract affine-gauge-normalized keys when the
only free directions are scaling and offset. Higher
dimensional survivors require a separate all-different
check. A full physical key still needs an independently
supported plaintext interpretation. Use the same scan
on synthetic nine-panel data generated with a random
q, nonzero taps, and each corresponding joint equality
policy. Check the planted key and independent elimination.
All 1036 cells loaded and previously exposed. No blind
holdout, alphabet cap or language claim.
