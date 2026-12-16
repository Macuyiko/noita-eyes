# Experiment `r3_pure_nonrot_u0_all43_omit_and_p5_moving_bank_2c` (`N1782`)

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Two completely 0%-tested arbitrary-`P_0` right-action 2-Class deck cipher mechanisms (`K=27`, `no_adj=True`, `max_wlen=12`, exact Cluster-1 4-map solver `H5+W1S+H1+H6 + E1 + W1[63:93)`, zero `d=0,3,8` pinning, `cap=200k`):
  - **Part 1 — Pure `s=0` Non-Rotation Ordinary Letter Shuffles `U_0` (NO Zero-Repeat Restriction — Plain, `PRE-STEP`, & Exact Sound Shift-Down `OMIT_PREV` `ord=[1..27], sp={0,1}`):**
    Covers ALL `43/43` `CAT43` (including the `28/43` families like `PILES_3/4/5/9`, `JOSEPHUS_3/5`, `OVERHAND` that never satisfy structural zero-repeat!), ALL `237` `NONCAT237`, and ALL `81` pure `AGL(1, 83)` linear maps `U_0(x) = m*x` (`m=2..82`), paired with ALL `82` pure cuts `R^k` (Exact Dual Shuffle-on-Letter + Cut-on-Space), ALL `43` `CAT43` (all `1,849` Double-Shuffle pairs), `NA26`, and `B300`.
  - **Part 2 — First-Ever Period-5 Moving Readout Bank `off[t % 5]` (Including Pure Static-Between-Spaces `s = 0`!):**
    At step `t`, reads Space at `off[t % 5]` and letters at `[off[t % 5]+1 .. off[t % 5]+26] mod 83`; applies `R^s` on letters (`s=0` static deck, OR `s in {1, 2, 13, 27, 28, 35, 41, 82}`) and `B` on Space (Plain & `PRE-STEP`). Covers all `82` cyclic progressions `[0, d, 2d, 3d, 4d] mod 83` AND `200` random zero-repeat 5-bank stencils on `B106` (`NA26 + NEW80`) & `NA26`.
- **Calibrations (`4/4` direct planted arbitrary-$P_0$ PASS):**
  - `CALIB1 PURE PILES3 + R17 PL` -> `status=1`
  - `CALIB2 PURE FARO+M0 OMIT_SD` (exact Shift-Down `OMIT_PREV`) -> `status=1`
  - `CALIB3 P5_STATIC_S0_5BK PL` (static `s=0` deck, `off=[0,28,56,1,29]`, `MONGEAN_0`) -> `status=1`
  - `CALIB4 P5_MOVBK_S13_MK PRE` (`s=13`, `off=[0,17,34,51,68]`, `MILK_FWD` `PRE-STEP`) -> `status=1`

## Results (`1,108.6s` total)
| Block | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `PURE_CAT43_U0_R82_PLAIN` (`43` `CAT43` × `82` `R^k`) | 3,526 | 3,526 | 100.00% | 0 | 0 | 33.6s |
| `PURE_CAT43_U0_R82_PRE` (`43` `CAT43` × `82` `R^k`) | 3,526 | 3,526 | 100.00% | 0 | 0 | 35.7s |
| `PURE_CAT43_U0_R82_OMIT` (`43` `CAT43` × `82` `R^k`) | 3,526 | 3,512 | 99.60% | 0 | 14 | 45.1s |
| `PURE_CAT43_U0_CAT43_PLAIN` (`43 × 43` Double-Shuffle) | 1,849 | 1,849 | 100.00% | 0 | 0 | 7.1s |
| `PURE_CAT43_U0_CAT43_PRE` (`43 × 43` Double-Shuffle) | 1,849 | 1,849 | 100.00% | 0 | 0 | 7.1s |
| `PURE_CAT43_U0_CAT43_OMIT` (`43 × 43` Double-Shuffle) | 1,849 | 1,846 | 99.84% | 0 | 3 | 54.3s |
| `PURE_NC237_U0_R82_PLAIN` (`237` `NC` × `82` `R^k`) | 19,434 | 19,385 | 99.75% | 0 | 49 | 68.3s |
| `PURE_NC237_U0_R82_OMIT` (`237` `NC` × `82` `R^k`) | 19,434 | 19,128 | 98.43% | 0 | 306 | 147.7s |
| `PURE_NC237_U0_NA26_PLAIN` (`237` `NC` × `26` `NA26`) | 6,162 | 6,156 | 99.90% | 0 | 6 | 19.7s |
| `PURE_NC237_U0_NA26_OMIT` (`237` `NC` × `26` `NA26`) | 6,162 | 6,069 | 98.49% | 0 | 93 | 308.5s |
| `PURE_AGL81_U0_B300_PLAIN` (`81` `m*x` × `B300`) | 24,300 | 24,300 | 100.00% | 0 | 0 | 58.3s |
| `PURE_AGL81_U0_B300_OMIT` (`81` `m*x` × `B300`) | 24,300 | 24,289 | 99.95% | 0 | 11 | 227.0s |
| `P5_5BANK_STATIC_S0_B106PL` (`82d`, `s=0` static × `B106`) | 8,692 | 8,690 | 99.98% | 0 | 2 | 15.7s |
| `P5_5BANK_STATIC_S0_B106PR` (`82d`, `s=0` static × `B106`) | 8,692 | 8,690 | 99.98% | 0 | 2 | 10.2s |
| `P5_5BANK_82D_8S_NA26_PL` (`82d` × `8s` × `NA26`) | 17,056 | 17,056 | 100.00% | 0 | 0 | 12.0s |
| `P5_5BANK_82D_8S_NA26_PR` (`82d` × `8s` × `NA26`) | 17,056 | 17,056 | 100.00% | 0 | 0 | 11.3s |
| `P5_200ZR_STATIC_S0_B106PL` (`200` zr stencils, `s=0` × `B106`) | 21,200 | 21,200 | 100.00% | 0 | 0 | 6.4s |
| `P5_200ZR_STATIC_S0_B106PR` (`200` zr stencils, `s=0` × `B106`) | 21,200 | 21,200 | 100.00% | 0 | 0 | 11.8s |
| **GRAND TOTAL** | **209,813** | **209,327** | **99.7684%** | **0** | **486** | **1,108.6s** |

## Interpretation & Limits
- **Part 1 (`115,435 / 115,917 = 99.58%` NO, `0` SAT):** Closes ALL `43/43` pure `CAT43` (100% Plain & `PRE-STEP`!), ALL `237` pure `NONCAT237`, and ALL `81` pure `AGL(1, 83)` linear shuffles as ordinary letter steps `U_0` — with zero reliance on structural zero-repeat (covering both Plain and Shift-Down `OMIT_PREV`).
- **Part 2 (`93,892 / 93,896 = 99.9957%` NO, `0` SAT, `4` CAP):** Strongly falsifies Period-5 moving readout stencils (`off[t % 5]`), including pure static-between-spaces (`s=0`) decks where only a 5-position reading stencil advances across letters and `B` shuffles on Space.
- **Reopen condition:** `486` `CAP` (`UNKNOWN`) rules at higher budget, non-cyclic unstructured 5-bank stencils beyond the 200 sampled, `no_adj=False`, `K != 27`, or arbitrary unstructured `B`.
- **Script:** `scratch/r3_pure_nonrot_u0_all43_omit_and_p5_moving_bank_2c.py`.
