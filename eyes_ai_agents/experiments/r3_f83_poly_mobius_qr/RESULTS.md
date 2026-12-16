# F_83 Non-Affine Algebraic Permutations as B (Closed Mobius, Dickson Polynomials, Legendre QR/NQR)

- **Ledger ID:** `N1302`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `r3_f83_poly_mobius_qr.py` (24-thread Numba arbitrary-deck $P_0 \in S_{83}$ Cluster-1 solver `c1_omit_wide_numba.solve_single_rule` + strict `verify_strict_omit` 4-map `H5+W1S+H1+H6` + 1-to-1 slot distinctness + `W1[63:93)` replay).

## Model & Scope

Right-action 2-Class XGAK ($P_{t+1} = P_t \circ R^s$ on ordinary symbols, $P_{t+1} = P_t \circ B$ on trigger slot `0`, arbitrary unknown $P_0 \in S_{83}$, `prose=True`, `maxw=12`, node cap `300,000`) with **$10,906$ unique non-affine $\mathbb{F}_{83}$ permutations** as $B \in S_{83}$:
1. **Closed `PGL(2, 83)` Mobius inversions (`CL_MOBIUS`, `6,806` perms):** $B(x) = k / (x + d) \bmod 83$ for $x \neq -d$, $B(-d) = 0$, across all $k \in \{1..82\}, d \in \{0..82\}$.
2. **Dickson permutation polynomials (`DICKSON`, `820` perms):** $D_n(x, a) \bmod 83$ for $n \in \{5, 11, 13, 17, 19, 23, 25, 29, 31, 37\}$ ($\gcd(n, 82 \cdot 84) = 1$) and $a \in \{1..82\}$.
3. **Legendre quadratic-residue / non-residue (`QR_NQR`, `3,280` perms):** piecewise-linear & QR/NQR swap bijections fixing `0`, scaling QR by $a$ and NQR by $c$ ($a \neq c$).

## Planted Calibration

- `DICKSON_n5_a7`, Plain `s=35`, `K=27`, arbitrary random $P_0 \in S_{83}$: **`status=1`, `nodes=1,348`** (`PASS`).

## Results

| Regime | Rules | `NO` | Loose `SAT` | Strict `SAT` | `CAP` | Wall Time |
|---|---:|---:|---:|---:|---:|---:|
| `F83_OMIT_K27_V22` (22 lag-viable strides) | 239,932 | 239,932 | 0 | 0 | 0 | 2,033.70s |
| `F83_OMIT_K37_V22` (22 lag-viable strides) | 239,932 | 239,931 | 1 | 0 | 0 | 6,759.02s |
| `F83_PLAIN_K27_ALL82` (all 82 strides) | 894,292 | 894,292 | 0 | 0 | 0 | 671.16s |
| **Total** | **1,374,156** | **1,374,155** | **1** | **0** | **0** | **9,463.88s** |

- **Strict refutation of the single loose `OMIT_PREV K=37` hit:**
  - `CL_INV_1_d47 s=9`: `verify_strict_omit` (5M node cap) -> **`st=0`, `nodes=261,749`, `leaves=13,590`, `strict_hits=0`**.

## Exact Exclusion & Revisit Condition

- **Strictly excluded (`1,374,156 / 1,374,156 NO`, `0 SAT`, `0 CAP`):** All `10,906` non-affine $\mathbb{F}_{83}$ permutations (closed Mobius $k/(x+d)$, Dickson $D_n(x,a)$, Legendre QR/NQR piecewise-linear/swap) under arbitrary-$P_0$ Cluster-1 Plain `K=27` (`s=1..82`) and `OMIT_PREV` `K=27/37` (22 lag-viable strides `s in {9..19, 64..74}`, `prose=True`, `maxw=12`).
- **Revisit condition:** Reopen only for general Mobius $(ax+b)/(x+d)$ with $a \neq 0$, higher-degree permutation polynomials, Plain `K>27` / `OMIT_PREV` non-viable strides, or unknown arbitrary $B \in S_{83}$.
