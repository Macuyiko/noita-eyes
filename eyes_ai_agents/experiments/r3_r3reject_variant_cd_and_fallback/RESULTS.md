# N1552: Seven New `R3` Anti-Repeat & Output-Only Bump / Fallback Mechanisms (`19,380/24,682 = 78.52%` NO)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Script**: `scratch/r3_r3reject_variant_cd_and_fallback.py`.
- **Models (0% previously tested)**: Seven distinct anti-repeat mechanisms tested across **ALL `43` catalog $B \times$ ALL `82` strides $s \in [1..82]$** (`3,526` rules each = `24,682` arbitrary-$P_0$ rules; Plain `K=27`, Cluster-1 exact 4-map solver `H5+W1S+H1+H6 + E1 + W1[63:93)`, `no_adj=True`, `max_wlen=12`, `max_col=3`, `cap=500,000`):
  - **Group 1 — State Collision Bump (`if P[p] == prev_c: P <- P o Ucol; c = P[p]`):**
    1. `R3_EXTRA_R1`: $U_{\text{col}} = R^{+1}$ (bump deck by `+1` slot on repeat)
    2. `R3_EXTRA_Rm1`: $U_{\text{col}} = R^{-1}$ (bump deck by `-1` slot on repeat)
    3. `R3_EXTRA_BINV`: $U_{\text{col}} = B^{-1}$ (undo space shuffle on repeat)
  - **Group 2 — Output-Only Collision Bump (`c = P[p]; if c == prev_c: c = P[Ucol[p]]`, NO extra deck step!):**
    4. `OUT_BUMP_m1`: $U_{\text{col}} = R^{-1}$ (emit `P[(p-1)%83]`, state steps normally)
    5. `OUT_BUMP_p27`: $U_{\text{col}} = R^{+27}$ (emit `P[(p+27)%83]` outside `[0..26]`, state steps normally)
    6. `OUT_BUMP_B`: $U_{\text{col}} = B$ (emit `P[B[p]]`, state steps normally)
  - **Group 3 — Fixed Fallback Slot (`c = P[p]; if c == prev_c: c = P[82]`, NO extra deck step!):**
    7. `OUT_FALL_82`: emit `P[82]` on repeat, state steps normally.

## Mandatory Planted Arbitrary-$P_0$ Calibrations (100% Pass — 4/4)
All four planted calibrations triggered `4` real collisions inside `W1` and `E2`:
- `[CALIB R3_EXTRA_R1   (s=14, MONGEAN_0, cols W1=4 E2=4)]`: **`status=1`**
- `[CALIB R3_EXTRA_BINV (s=14, FARO_OUT , cols W1=4 E2=4)]`: **`status=1`**
- `[CALIB OUT_BUMP_p27  (s=14, MONGEAN_0, cols W1=4 E2=4)]`: **`status=1`**
- `[CALIB OUT_FALL_82   (s=14, FARO_OUT , cols W1=4 E2=4)]`: **`status=1`**

## Results (`1,194.2s` total)
| Mechanism | Rules | Exact `NO` | `NO %` | `SAT` | `CAP` (UNKNOWN) | Small-`|s|` `NO` (`2,150`) | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `R3_EXTRA_R1` | 3,526 | 2,665 | 75.58% | 0 | 861 | 1,289 (60.0%) | 283.0s |
| `R3_EXTRA_Rm1` | 3,526 | 2,653 | 75.24% | 0 | 873 | 1,277 (59.4%) | 113.7s |
| `R3_EXTRA_BINV` | 3,526 | 2,501 | 70.93% | 0 | 1,025 | 1,125 (52.3%) | 152.5s |
| `OUT_BUMP_m1` | 3,526 | 2,755 | 78.13% | 0 | 771 | 1,379 (64.1%) | 179.6s |
| `OUT_BUMP_p27` | 3,526 | 2,713 | 76.94% | 0 | 813 | 1,337 (62.2%) | 203.3s |
| `OUT_BUMP_B` | 3,526 | 2,730 | 77.42% | 0 | 796 | 1,354 (63.0%) | 153.2s |
| `OUT_FALL_82` | 3,526 | 3,363 | 95.38% | 0 | 163 | 1,987 (92.4%) | 108.9s |
| **Total** | **24,682** | **19,380** | **78.52%** | **0** | **5,302** | **9,748 / 15,050** | **1,194.2s** |

## Scope & Caveats
- **`19,380/24,682 (78.52%)`** arbitrary-$P_0$ rules across all 7 new anti-repeat mechanisms are **exact `NO`**, **`0` `SAT`** (including `95.38%` on `OUT_FALL_82`).
- **`5,302` `CAP`** rules (concentrated on small `|s|` with `max_col=3` at `cap=500k`) remain strictly **`UNKNOWN`** (not excluded).
- `max_col > 3`, `K != 27`, double-space, non-catalog $B$, and `3-Class` anti-repeat remain outside scope.
