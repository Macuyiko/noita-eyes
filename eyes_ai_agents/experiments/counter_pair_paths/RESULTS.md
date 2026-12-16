# Joint card pairs on the stationary opposite-swap path

Coupling all pairs narrows the starting positions only slightly
for D=33, S=8, and width 41 with a shared starting phase. No
label pair runs out of possible starting placements in either
Eyes header treatment.

Mark two labels and track their distinct stationary path slots
on the full shared ciphertext-prefix tree. If a marked label
is emitted, its position fixes the swap, which may also move
the other mark. When a different label is emitted, at most one
mark can move passively. The two labels can also stay if an
unmarked head is available. This gives an exact transition
relation in the two-mark projection. Unmarked choices may
disagree between projections, so the test is necessary only.

All 3,403 label pairs are screened. The table compares ordered
placements of a pair in distinct slots using independent marks
to the placements surviving the coupled trace. The final
columns propagate constraints between pairs until the set of
allowed individual label/slot edges stops shrinking.

| Scope | Independent pair placements | Coupled placements | Root edges before → after |
|---|---:|---:|---:|
| Eyes, raw 0 retained | 20,471,989 | 20,307,299 | 6,478 → 6,428 |
| Eyes, raw 0 external | 22,658,277 | 22,496,566 | 6,814 → 6,793 |
| Physical plant, raw 0 external | 20,006,222 | 19,812,480 | 6,404 → 6,284 |

The plant retains every true starting label/slot edge. The
audit independently checks five complete sampled pair tables
per case by enumerating the literal heads before running the
backwards trace. It also checks the single-mark counts in the
independent model and the resulting individual-edge counts.
It does not independently repeat the other pair tables.

The sole target is the previously exposed full 1,036-symbol
corpus and its explicit raw-0-external view. There are no
assumed input equalities. Coordinates are zero-based and
header-inclusive. Source, corpus, native checker and control
key hashes are recorded. The reductions are necessary
constraints and provide no recovered key or plaintext.
