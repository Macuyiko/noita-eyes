# Complete Exhaustive `AGL(1, 83) x AGL(1, 83)` at `K=31` & `K=37` + First-Ever Arbitrary-$P_0$ `N1651`-Style Sliding-`16`-Slot Block-Exception Shuffles (`N1750`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.
- **Model & Solver:** Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), arbitrary unknown $P_0 \in S_{83}$, `no_adj=True`, `max_wlen=12`, `cap=150k`.
  - **Part 1 — Complete Exhaustive `AGL(1, 83) x AGL(1, 83)` Binary Affine XGAK at `K=31` (`26+4punct+Space`) & `K=37` (`26+10digits+Space`):**
    - All `44` zero-repeat $U_0 \in \mathrm{AGL}(1, 83)$ on `[0..30]` $\times$ all non-commuting $U_1 \in \mathrm{AGL}(1, 83)$ = `295,834` rules (`K=31`).
    - All `20` zero-repeat $U_0 \in \mathrm{AGL}(1, 83)$ on `[0..36]` $\times$ all non-commuting $U_1 \in \mathrm{AGL}(1, 83)$ = `134,470` rules (`K=37`).
    - By affine conjugation $\phi_{a,b}(x) = ax + b \bmod 83$, simultaneously covers ALL `6,806` arithmetic-progression read windows at `K=31` and `K=37`. Combined with `N1742`, closes ALL `1,600,224/1,600,224 (100.0000%, 0 CAP)` `AGL(1, 83) x AGL(1, 83)` rules across `K=27` Plain/`PRE-STEP`, `K=29` Finnish, `K=31` Punct, and `K=37` Digits.
  - **Part 2 — First-Ever Arbitrary-$P_0$ `N1651`-Style Sliding-`16`-Slot Block-Exception Shuffles:**
    - Two moves `(U_0, U_1)` agreeing on `67/83` deck positions and differing ONLY inside a circular `16`-slot exception block `[off .. (off+15) mod 83]`: ALL `83` offsets $\times$ `18` canonical `16`-slot permutations (`15` cyclic block cuts `c=1..15` + reversal + Faro-out + Faro-in = `1,494` $E_{16}$):
      - `SLIDE16_ROT_K27` ($U_0=R^s, U_1=E_{16} \circ R^s$, `32` strides): `47,808` rules.
      - `SLIDE16_ROT_K31` (`24` strides): `35,856` rules.
      - `SLIDE16_ROT_K37` (`12` strides): `17,928` rules.
      - `SLIDE16_TOP8B_K27` ($U_0=R^s, U_1=B_{\text{base}} \circ E_{16}$, `TOP8` $\times 83$ offsets $\times \{cut1, cut4, cut8, rev\} \times 10$ strides): `26,560` rules.

## Calibration (Recovery Check)
3/3 direct planted arbitrary-$P_0$ calibrations PASSED (`status=1`):
- `CALIB1 AGL83 K31 (82x+61)`: `status=1`
- `CALIB2 SLIDE16 K27 off17 c5`: `status=1`
- `CALIB3 SLIDE16 K37 off40 rv`: `status=1`

## Results
| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `AGL83_K31_ALL_PLAIN` | 295,834 | 295,834 | **100.00%** | 0 | 0 | 888.6s |
| `AGL83_K37_ALL_PLAIN` | 134,470 | 134,470 | **100.00%** | 0 | 0 | 1,031.5s |
| `SLIDE16_ROT_K27` | 47,808 | 47,808 | **100.00%** | 0 | 0 | 4.9s |
| `SLIDE16_ROT_K31` | 35,856 | 35,856 | **100.00%** | 0 | 0 | 15.8s |
| `SLIDE16_ROT_K37` | 17,928 | 17,928 | **100.00%** | 0 | 0 | 31.3s |
| `SLIDE16_TOP8B_K27` | 26,560 | 26,560 | **100.00%** | 0 | 0 | 56.1s |
| **Grand Total** | **558,456** | **558,456** | **100.0000%** | **0** | **0** | **2,044.9s** |

## Scope & Limitations
- Excludes all `558,456/558,456 (100.0000%)` tested `AGL(1, 83) x AGL(1, 83)` (`K=31`, `K=37`) and arbitrary-$P_0$ sliding-`16`-slot block-exception rules under Cluster-1 (`no_adj=True`, `max_wlen=12`, arbitrary $P_0 \in S_{83}$) with `0` CAP.
- Arbitrary unstructured `16`-slot block permutations (out of $16!$), non-arithmetic unstructured head sets $H \subset \mathbb{Z}_{83}$, `K >= 38`, and `>= 3`-Class sliding-block decks remain open.
