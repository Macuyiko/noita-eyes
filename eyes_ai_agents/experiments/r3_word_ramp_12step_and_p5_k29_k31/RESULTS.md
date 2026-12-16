# First-Ever 12-Step Within-Word Progressive/Ramping Strides & Combined Word-Parity + Word-Length Space (`Plain` & `PRE-STEP`) + Period-5 `K=29/K=31` & `2,000` Random 5-Tuples (`127,488/127,488 = 100.0000%` NO, `0` CAP) (`N1770`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.

## Model & Calibration
- **Model:** Arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), `no_adj=True`, `max_wlen=12`, **ZERO `d=0,3,8` pinning**, `cap=200k`.
  - **Part 1 (`solve_word_ramp12`):** Arbitrary 12-step within-word letter-move table `U_let[0..11]` + 13-step Space table `U_sp[0..12]` (`Plain` & `PRE-STEP`, exact `wlW == wlE` synchronization on Letter entries and exact `wlW != wlE` `PRE-STEP` Space resync at `d=0/4/5/31`), across `26` non-affine `CAT43` (`NA26`) & `106` non-affine `B`s (`NA26 + NEW80`).
  - **Part 2 (`solve_p5_timeclock_2c`):** Period-5 absolute-time clocked `2-Class` at `K=29` (Finnish, `500` random 5-tuples), `K=31` (Punct, `500` random 5-tuples), and `K=27` (`2,000` random 5-tuples in `[27..56]^5`) $\times$ `26` `NA26`.
- **Calibrations (4/4 PASS, `status=1`):**
  1. `CALIB1 WRAMP_LIN_PLAIN` ($s(wl) = 28 + 2 \cdot wl$, `MONGEAN_0`): `status=1`.
  2. `CALIB2 WRAMP_COMBO_PRE` ($s(wl) = 28 + 2 \cdot wl$ combined with $U_{\text{sp}}(wl) = B^{wl}$, `KLONDIKE_p1`, `PRE-STEP`, mismatched `wlW=8 != wlE=4` entering `h5[0]=0`): `status=1`.
  3. `CALIB3 WRAMP_FIB_PLAIN` ($s(wl) = 27 + \text{fib}[wl]$, `MONGEAN_0`): `status=1`.
  4. `CALIB4 P5_K29_FIN_PL` (`K=29` Finnish 5-tuple, `MONGEAN_0`): `status=1`.

## Results (`199.5s` total)

| Group | Family & Scope | Rules | Exact `NO` | Rate | `SAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `WRAMP_LIN13_NA26_PLAIN` | Linear ramp $s_0 + c \cdot wl$ (`13` slopes $c \in \{-5..-1,1..5,7,11,13\} \times 28s \times 26$ `NA26`, Plain) | 9,464 | 9,464 | **100.00%** | 0 | 0 | 28.7s |
| `WRAMP_LIN13_NA26_PRE` | Same (`PRE-STEP`) | 9,464 | 9,464 | **100.00%** | 0 | 0 | 23.9s |
| `WRAMP_NONLIN8_B106_PL` | `8` nonlinear ramps (Quad $\pm wl^2$, Triang, Fib, Mult, Exp $2^{wl}$, Alt, Mod-5) $\times 10s \times 106$ `B`s (Plain) | 8,480 | 8,480 | **100.00%** | 0 | 0 | 17.6s |
| `WRAMP_NONLIN8_B106_PRE` | Same (`PRE-STEP`) | 8,480 | 8,480 | **100.00%** | 0 | 0 | 20.6s |
| `WCOMBO_PAR_WLEN_NA26_PL` | Combined `Word-Parity` + `Word-Len Space` ($R^{\pm wl}\circ B, B^{wl}$) $\times 26$ `NA26` (Plain) | 4,680 | 4,680 | **100.00%** | 0 | 0 | 1.0s |
| `WCOMBO_PAR_WLEN_NA26_PRE` | Same (`PRE-STEP`) | 4,680 | 4,680 | **100.00%** | 0 | 0 | 10.8s |
| `WNC_TG_INIT_B106_PL` | Non-commuting word-initial (`wl==0` uses `Two-Gear`, `wl>=1` uses $R^s$) $\times 106$ `B`s | 4,240 | 4,240 | **100.00%** | 0 | 0 | 8.7s |
| `P5_K29_500TUP_NA26` | Period-5 `K=29` Finnish (`500` random 5-tuples $\times 26$ `NA26`) | 13,000 | 13,000 | **100.00%** | 0 | 0 | 13.7s |
| `P5_K31_500TUP_NA26` | Period-5 `K=31` Punct (`500` random 5-tuples $\times 26$ `NA26`) | 13,000 | 13,000 | **100.00%** | 0 | 0 | 9.6s |
| `P5_K27_2000RAND_NA26` | Period-5 `K=27` (`2,000` random 5-tuples $\times 26$ `NA26`) | 52,000 | 52,000 | **100.00%** | 0 | 0 | 23.9s |
| **Grand Total** | | **127,488** | **127,488** | **100.0000%** | **0** | **0** | **199.5s** |

## Scope & Limitations
- Exact `100.0000%` zero-CAP exclusion within the stated Cluster-1 12-step within-word table and Period-5 `K=27/29/31` models (`arbitrary P_0 in S_83`, `no_adj=True`, `max_wlen=12`, zero `d=0,3,8` pinning).
- Reopen for arbitrary unstructured 12-step within-word tables, `no_adj=False`, `max_wlen > 12`, or arbitrary unstructured `B`.
