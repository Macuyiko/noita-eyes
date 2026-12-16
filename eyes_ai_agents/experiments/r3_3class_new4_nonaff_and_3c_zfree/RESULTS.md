# First-Ever `3-Class` E1-Anagram-Sound & Non-Commuting `3-Class` on the `4` New Non-Affine Families + First-Ever Format-Free `ZFREE` `3-Class` (`N1765`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.

## Model & Calibration
- **Model:** Arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`, Exact Prime-83 Multiset-Anagram Union at `privW` & `d=4..7` for Parts 1 & 3; `MAX_AE=16,384` exact non-commuting BFS for Part 2).
  - **Part 1 (`80` canonical non-affine `B`s: `20` each from `2D_GRID`, `FEISTEL_XOR_LFSR`, `DLOG_EXP_QR`, `PHYSICAL`):** `6 rels x 28s` (`V5`, `ALPH`) & `22s` (`PUNCT4`), `cap=2M`.
  - **Part 2 (Non-Commuting `3-Class`, `U_0 = R^s`, `U_1 = B_1`, `U_sp = B_2`):** `8` canonical non-affine reps (`G9x9_r0_TR`, `G9x9_r0_SHR3`, `XOR_1`, `FEIST3_1_1_1`, `EXP_2_HI`, `EXP_2_c16`, `OVERHAND_c2`, `KLONDIKE_p1`) $\to$ all `56` ordered distinct pairs $\times 10$ core strides across `V5` (`K=27`) and `PUNCT4` (`K=31`), `cap=1.5M`.
  - **Part 3 (First-Ever Format-Free `ZFREE` `3-Class`, `max_wlen=99`, `max_adj_sp=2` allowing double spaces `[0,0]` and unbounded word lengths, E1-anagram-sound!):** `10` non-affine flagship `CAT43` `B`s (`MONGEAN_0/1/INV_0`, `FARO_IN/INV`, `MILK_FWD/INV`, `REV_HALF0`, `JOSEPHUS_2`, `PILES_5_FWD`) $\times 6$ rels $\times 10$ core strides across `V5`, `ALPH`, `EVEN`, `ETAO`, `FIN8V`, `cap=3M`.
- **Calibrations (3/3 PASS):**
  1. `CALIB1 3C_ANAG 2DGRID V5` (`G9x9_r0_SHR3`, anagrammed `E1/W1`): `status=1`.
  2. `CALIB2 NC3C FEIST+KL V5` (`R[35], FEIST3_1_1_1, KLONDIKE_p1`): `status=1`.
  3. `CALIB3 3C_ZFREE DUAL` (`KLONDIKE_p1`, double-space `[0,0]` + 13-letter word + anagrammed `E1/W1`): `strict=0, zfree=1`.

## Results (`2,566.8s` total)

| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `NEW80_3C_V5_2M` | 13,440 | 13,440 | **100.00%** | 0 | 0 | 515.0s |
| `NEW80_3C_ALPH_2M` | 13,440 | 13,440 | **100.00%** | 0 | 0 | 790.6s |
| `NEW80_3C_PUNCT4_2M` | 10,560 | 10,560 | **100.00%** | 0 | 0 | 463.4s |
| `NC3C_NEW8x7_V5_1.5M` | 560 | 560 | **100.00%** | 0 | 0 | 89.8s |
| `NC3C_NEW8x7_P4_1.5M` | 560 | 560 | **100.00%** | 0 | 0 | 69.7s |
| `ZFREE_3C_NA10_V5_3M` | 600 | 600 | **100.00%** | 0 | 0 | 92.4s |
| `ZFREE_3C_NA10_ALPH_3M` | 600 | 600 | **100.00%** | 0 | 0 | 106.3s |
| `ZFREE_3C_NA10_EVEN_3M` | 600 | 600 | **100.00%** | 0 | 0 | 75.8s |
| `ZFREE_3C_NA10_ETAO_3M` | 600 | 599 | **99.83%** | 0 | 1 | 167.9s |
| `ZFREE_3C_NA10_FIN8_3M` | 600 | 587 | **97.83%** | 0 | 13 | 134.3s |
| **Grand Total** | **41,560** | **41,546** | **99.9663%** | **0** | **14** | **2566.8s** |

## Scope & Limitations
- Exact exclusion within the stated Cluster-1 `3-Class` models (bracketed `d=0,3,8`, arbitrary $P_0 \in S_{83}$). All `14` CAPs (`1` `ETAO` + `13` `FIN8V` in `ZFREE_3C`) remain strictly `UNKNOWN`.
- Reopen for the `14` `ZFREE_3C` CAPs at higher cap, unbracketed `ZFREE_3C`, `>= 4`-Class, or arbitrary unstructured `B`.
