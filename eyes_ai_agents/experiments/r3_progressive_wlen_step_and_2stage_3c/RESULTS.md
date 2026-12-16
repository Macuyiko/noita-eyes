# First-Ever Progressive Word-Position Rotation `2-Class` XGAK, `2-Stage`/`Cut-Shifted` E1-Anagram `3-Class`, and `K=30..37`/Finnish E1-Anagram `3-Class` (`N1602`)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed; zero-based, header-inclusive, half-open).
- **Model & Scope**: Exact Cluster-1 4-map arbitrary-`P_0 in S_83` solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`, `no_adj=True`, `max_wlen=12`):
  1. **Part 1 — First-Ever Progressive Word-Position Rotation `2-Class` XGAK (ZERO `d=0,3,8` pinning, ALL shared starting `wl_0 in [0..12]` at pos `25`):**
     - Letter at word-offset `wl` (`0, 1, 2, ...`) steps by `R^{(s + c*wl) mod 83}` (`c in {+1, -1, +2, -2}`) or triangular `R^{s*(wl+1)}`; Space applies `B` and resets `wl = 0`.
     - Scope: `CAT43 + NONCAT237 = 280 B` (`c=+1,-1,+2,-2`), `CAT43 x all 82s` (`PROG_TRI`), and all `3,297` `PRNG10` (`LuaJIT2.1 + 9` engines) `B`s (`c=+1,-1`, `8` core strides) = **`73,638` rules**.
  2. **Part 2 — First-Ever `2-Stage` Compositions (`B_a o B_b`, `TOP12 x TOP12`) & `Cut-Shifted` (`R^k o B` & `B o R^k`, `TOP8 x 16` canonical cuts) in E1-Anagram-Sound `3-Class VOWELS_5`** (`6 rels x 10 core s`, bracketed `d=0,3,8`, `cap=300k`): **`20,280` rules**.
  3. **Part 3 — E1-Anagram-Sound Reopening of `3-Class` `K=30/33/37` (`VOWELS_5`) & Finnish `FIN9V`/`FIN_FRT3`/`FIN_BCK3`** (`TOP8 x 6 rels`, bracketed `d=0,3,8`, `cap=500k`): **`6,144` rules**.

## Mandatory Planted Calibrations (`3/3` PASS)
1. `CALIB1 PROG_P1 wl0=3 FO`: `status=1` (recovers `c=+1, s=27, FARO_OUT`, mid-word start `wl_0=3` at pos `25`, arbitrary `P_0`).
2. `CALIB2 PROG_TRI wl0=3 M0`: `status=1` (recovers triangular `R^{s*(wl+1)}` on `MONGEAN_0`, arbitrary `P_0`).
3. `CALIB3 2STAGE FOoRV 3CV5`: `status=1` (recovers `2-Stage FARO_OUT o REV` with anagrammed `E1/W1` in E1-anagram-sound `3-Class V5`).

## Results (`1262.7s` total)

| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `PROG_P1_280B` | `5,880` | `5,880` | `100.00%` | `0` | `0` | `17.2s` |
| `PROG_M1_280B` | `5,880` | `5,880` | `100.00%` | `0` | `0` | `14.7s` |
| `PROG_P2_280B` | `2,800` | `2,800` | `100.00%` | `0` | `0` | `5.5s` |
| `PROG_M2_280B` | `2,800` | `2,800` | `100.00%` | `0` | `0` | `5.9s` |
| `PROG_TRI_CAT43` | `3,526` | `3,526` | `100.00%` | `0` | `0` | `7.4s` |
| `PROG_P1_PRNG10` | `26,376` | `26,376` | `100.00%` | `0` | `0` | `65.3s` |
| `PROG_M1_PRNG10` | `26,376` | `26,376` | `100.00%` | `0` | `0` | `66.3s` |
| `ANAG_3C_2STAGE_V5` | `6,780` | `6,203` | `91.49%` | `0` | `577` | `205.6s` |
| `ANAG_3C_CUT16_V5` | `13,500` | `13,083` | `96.91%` | `0` | `417` | `391.8s` |
| `ANAG_3C_V5_K30` | `1,152` | `1,090` | `94.62%` | `0` | `62` | `66.5s` |
| `ANAG_3C_V5_K33` | `864` | `648` | `75.00%` | `0` | `216` | `48.4s` |
| `ANAG_3C_V5_K37` | `480` | `384` | `80.00%` | `0` | `96` | `107.2s` |
| `ANAG_3C_FIN9V_K30` | `1,152` | `877` | `76.13%` | `0` | `275` | `105.5s` |
| `ANAG_3C_FIN_FRT3` | `1,248` | `1,246` | `99.84%` | `0` | `2` | `45.8s` |
| `ANAG_3C_FIN_BCK3` | `1,248` | `1,247` | `99.92%` | `0` | `1` | `45.7s` |
| **Grand Total** | **`100,062`** | **`98,416`** | **`98.3550%`** | **`0`** | **`1,646`** | **`1262.7s`** |

## Scope & Revisit Conditions
- `1,646` capped `3-Class` rules remain strictly `UNKNOWN` (not excluded).
- Other progressive `U(wl)` schedules (`|c|>=3`), `OMIT_PREV`/`PRE-STEP` progressive `2-Class`, unbracketed `d=0,3,8` `3-Class`, non-`V5` `2-Stage`/`Cut`, and arbitrary unstructured `B in S_83` are outside scope.
