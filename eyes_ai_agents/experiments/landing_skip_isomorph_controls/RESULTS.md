# Shared inputs seldom reproduce the Eyes' three isomorphs

None of the 32,768 N949 controls reproduced all three exact
ciphertext repetition patterns. The controls shared the 93 proposed
input equalities, the actual panel lengths and openings, and the
five lag-two returns. The test used the three exposed window
placements and included their two opening state cells.

| Window | Repeated positions in Eyes | Cross-parity repeated pairs in Eyes | Exact synthetic matches | At least as many repeated positions |
| --- | ---: | ---: | ---: | ---: |
| H1 | 6 | 5 | 539 | 139 |
| H2 | 3 | 0 | 520 | 468 |
| H3 | 7 | 1 | 472 | 118 |

These counts apply to four specified input generators and fixed
window placements. The Eyes windows were historically selected
for structure, and the experiment does not reproduce that search.
It provides no p-value or cipher-family exclusion.

## Cross-parity repeats locate required skips

Let D_i be the difference between the two aligned ranks at
position i. Under an equal input, D_i differs from D_(i-2)
only if one side skips and the other does not. A cross-parity
repeat matches D_i to D_j for i and j of opposite parity. In
a window that is not translated, adjacent displacements differ.
The even path must therefore change before reaching D_(j-1),
and the odd path must change before reaching D_j.

H1 contains five such matched pairs and H3 contains one.
The H1 pair at aligned offsets 8 and 11 forces asymmetric
skips at both E2[49]↔E2[84] and E2[50]↔E2[85] if H1 is
not translated. These are two individual input ties with
required mode differences. At least one of H1 and H3 must
change its parity displacements because N950 rules out their
joint translation. None of the simulated H1 or H3 windows
combined an exact match, at least the corresponding Eyes
counts of repeated positions and cross-parity pairs, and
a change in parity displacement.

| Translation case | Minimum distinct skips in the Boolean projection |
| --- | ---: |
| No translated window | 6 |
| Only H1 translated | 2 |
| Only H2 translated | 6 |
| Only H3 translated | 4 |

Disjoint interval supports independently certify these
lower bounds, and Boolean mode assignments reach them.
They are location constraints, and they leave the stronger
unconditional seven-skip bound under the 93 hypotheses in
place. The earlier cap-seven search was not rerun here.

The checker independently regenerated all 32,768 traces,
reconstructed all target and control repeat pairs, and
verified the disjoint support proofs. All datasets use the
full 1,036 cells and zero-based, header-inclusive, half-open
coordinates. Data, models and audit hashes appear in the
JSON artifacts. No ring key or plaintext was recovered.
