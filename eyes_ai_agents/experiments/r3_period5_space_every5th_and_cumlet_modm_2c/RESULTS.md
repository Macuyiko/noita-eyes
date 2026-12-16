# Three 0%-Tested Periodic & Cumulative-Letter-Counter 2-Class Deck Machines (`N1789`)

## Scope & Setup
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), `K=27` (`Space=0`, `Letters=1..26`), `no_adj=True`, `max_wlen=12`, **ZERO `d=0,3,8` pinning**, `cap=200k`.
- **Calibrations (`4/4` PASS):**
  - `CALIB1 P5_SP_NOITA_PL`: `status=1` (Period-5 cut-shifted Space `MONGEAN_0 o R^{NOITA[t%5]}`, Plain)
  - `CALIB2 P5_EVERY5_DUAL_PR`: `status=1` (`t%5==2 -> MILK_FWD`, `Space=MONGEAN_0`, `PRE-STEP`)
  - `CALIB3 P5_EVERY5_PURE_PL`: `status=1` (`t%5==0 -> MONGEAN_0`, `Space=R^s`, Plain)
  - `CALIB4 CUMLET_M5_DUAL_PL`: `status=1` (`let_cnt % 5 == 0 -> MILK_FWD`, `Space=MONGEAN_0`, Plain)
- **Script:** `scratch/r3_period5_space_every5th_and_cumlet_modm_2c.py` (`213.6s` total wall time).

## Results

| Slice | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Wall Time |
|---|---:|---:|---:|---:|---:|---:|
| `P1A_SP5_CUTS_B300_PL` (`12` 5-phase cut pats × `B300` × `6s`, Plain) | 21,600 | **21,600** | **100.00%** | 0 | 0 | 34.1s |
| `P1A_SP5_CUTS_B300_PRE` (`12` 5-phase cut pats × `B300` × `6s`, `PRE`) | 21,600 | **21,600** | **100.00%** | 0 | 0 | 11.4s |
| `P1B_SP5_BINV_NA26_PL` (`30` `{B,B^-1}^5` × `NA26` × `8s`, Plain) | 6,240 | **6,240** | **100.00%** | 0 | 0 | 2.2s |
| `P1B_SP5_BINV_NA26_PRE` (`30` `{B,B^-1}^5` × `NA26` × `8s`, `PRE`) | 6,240 | **6,240** | **100.00%** | 0 | 0 | 2.8s |
| `P1C_SP5_5DIST_NA26_PL` (`500` 5-distinct `NA26` × `10s`, Plain) | 5,000 | **5,000** | **100.00%** | 0 | 0 | 2.9s |
| `P1C_SP5_5DIST_NA26_PRE` (`500` 5-distinct `NA26` × `10s`, `PRE`) | 5,000 | **5,000** | **100.00%** | 0 | 0 | 4.1s |
| `P2A_EVERY5_PURE_B300_PL` (`t%5==r` × `5r` × `B300` × `6s` × `2 s_sp`, Plain) | 18,000 | **18,000** | **100.00%** | 0 | 0 | 6.5s |
| `P2A_EVERY5_PURE_B300_PRE` (`t%5==r` × `5r` × `B300` × `6s` × `2 s_sp`, `PRE`) | 18,000 | **18,000** | **100.00%** | 0 | 0 | 9.5s |
| `P2A_EVERY5_PURE_PRNG10` (`t%5==0` × ALL `3,297 PRNG10` × `5s`, Plain) | 16,485 | **16,485** | **100.00%** | 0 | 0 | 6.5s |
| `P2B_EVERY5_DUAL_NA26SQ` (`26x26 NA26` × `5r` × `4s`, Plain) | 13,520 | **13,520** | **100.00%** | 0 | 0 | 7.9s |
| `P2B_EVERY5_DUAL_B300_PL` (`(B,B)/(B,B^-1)` × `B300` × `5r` × `6s`, Plain) | 18,000 | **18,000** | **100.00%** | 0 | 0 | 7.5s |
| `P2B_EVERY5_DUAL_B300_PRE` (`(B,B)/(B,B^-1)` × `B300` × `5r` × `6s`, `PRE`) | 18,000 | **18,000** | **100.00%** | 0 | 0 | 9.7s |
| `P3_CUMLET_M2..6_B300_PL` (`let_cnt%M==0`, `M=2..6`, Pure+Dual `B300` × `4s`, Plain) | 18,000 | **18,000** | **100.00%** | 0 | 0 | 45.4s |
| `P3_CUMLET_M2..6_B300_PRE` (`let_cnt%M==0`, `M=2..6`, Pure+Dual `B300` × `4s`, `PRE`) | 18,000 | **18,000** | **100.00%** | 0 | 0 | 7.7s |
| **Grand Total** | **203,685** | **203,685** | **100.0000%** | **0** | **0** | **213.6s** |

## Conclusions (Model-Conditional)
All `203,685` tested rules across Period-5 Time-Clocked Space Shuffles (`65,680`), Every-5th-Position Shuffles (`102,005`), and Cumulative Non-Space Letter-Counter Mod-`M` (`M=2..6`, `36,000`) are exact `NO` (`0` SAT, `0` CAP) within the stated `K=27`, `no_adj=True`, `max_wlen=12` Cluster-1 scope.
