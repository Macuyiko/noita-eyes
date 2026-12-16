# Experiment `r3_cutat_stutter_b_indep_and_17mtx_c2_mtf24_closure` (`N1787`)

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Part 1 — Exact `B`-Independent Linear `Cut-at-Used-Card(c, a)` Theorem (`s_t = (c*p_t + a) mod 83`, ALL `6,806` `(c, a)` pairs):**
  - Exact exhaustive zero-repeat census across all `c in [1..82], a in [0..82]` (`K=27`, `L=[1..26], Sp={0}`).
  - Exact `B`-independent stutter-island obstruction on `W1[33:37) = [25, 26, 54, 20]` vs `E1[33:37) = [40, 51, 65, 26]` (4 letters on both sides, card `26` at `W1[34] = E1[36]` + resync at pos `37`, yielding `(c-1)*p_1 + c*(p_2 + p_3) + (1-c)*q_3 + 2a == 0 mod 83`; for `c=1`: `p_2 + p_3 + 2a == 0 mod 83`), holding for **EVERY Space shuffle `B in S_83` (including arbitrary unstructured `B`)**!
- **Part 2 — High-Cap (`25M`) Closure of Final `24` `N1784` `Move-to-Front` (`MTF Y=0`) `NA26` CAPs:**
  - Re-tested all `24` remaining `N1784` `MTF(p) o R^s` (`Y=0`) CAPs across `NA26 × 30` zero-repeat strides (`s in [27..56]`) at `cap=25M` using the Shared-`P_0` coupled `W1[1:96) + E2[1:106)` deterministic-replay solver (`prop_singletons + intersect_rhs`).
- **Part 3 — Coupled Cluster-2 (`H3 + M_late`, `34` cells without Shared-$P_0$ prefix) Benchmark (`2/2` calibs PASS):**
  - `CALIB1 C2_SWP_X27_S0_P9R` -> `status=1`; `CALIB2 C2_MTX_X41_S28_M0` -> `status=1`.
  - Audited `SWP X=27 s=0 PILES_9_REV` (`cap=25M`) and all `90` `N1775` `MTX` `W1/E2` coarse `cSAT`s (`cap=5M`).

## Results (`278.5s` total)
1. **Part 1 — Exact `B`-Independent Linear `Cut-at-Used-Card(c, a)` Theorem:**
   - Among all `6,806` `(c, a)` pairs, **only `109 / 6,806` (`1.60%`)** satisfy exact zero-repeat: `c=1` (`56` values `a in [1..56]`), `c=2` (`31` values `a in [0..30]`), `c=3` (`6`), `c=42` (`5`), `c=43` (`5`), `c=82` (`6` values `a in [53..58]`). All other `76` slopes `c` have **`0`** zero-repeat offsets.
   - Under `W1[33:37) / E1[33:37)` (4 letters, card `26` overlap + resync), **`31 / 56` (`55.36%`) of ALL zero-repeat `Cut-at-Used-Card(a)` (`c=1`) rules are `B`-independently excluded for EVERY `B in S_83`** (leaving `25 / 56` values of `a`; `78 / 109` across all `6` slopes).
2. **Part 2 — `100.0000%` Complete `CAT43` `Move-to-Front` (`MTF`) Closure (`780 / 780` `NA26` + `17` affine `N1759` = `1,290 / 1,290`!):**
   - ALL **`24 / 24`** remaining `N1784` `MTF` (`Y=0`) `NA26` CAPs closed to **exact `NO` in `6.8s`** (`0` `cSAT`, `0` `CAP`), pushing `MTF(p) o R^s` across ALL `30` zero-repeat strides × `NA26` to **`780 / 780` (`100.0000%`) exact `NO`, `0` `cSAT`, `0` `CAP`**!
3. **Part 3 — Local Coupled Cluster-2 (`34` cells without Shared-$P_0$ prefix):**
   - `SWP X=27 s=0 PILES_9_REV` (`status=1`, `0.00s`) and all `90` `MTX` `W1/E2` coarse `cSAT`s (`C2_cSAT=90`, `0.0s`) pass the 34-cell unprefixed local Cluster-2 1-card relaxation, confirming that full Shared-$P_0$ prefix (`E4[1:68)`) or exact 2-card/full-$p_t$ tracking is required to close those remaining coarse `1`-card leaks.
- **Script:** `scratch/r3_cutat_stutter_b_indep_and_17mtx_c2_mtf24_closure.py`.
