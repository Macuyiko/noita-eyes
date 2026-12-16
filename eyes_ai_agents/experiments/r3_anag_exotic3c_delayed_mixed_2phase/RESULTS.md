# Wave 6 E1-Anagram-Sound Exotic `3-Class` Reopening (`MIXED`, `DEL1_3C`) & First-Ever `2-Phase` Alternating-Space `3-Class` (`N1741`)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed; zero-based, header-inclusive, half-open).
- **Model & Scope**: Wave 6 of the E1-anagram-sound reopening of commuting `3-Class` XGAK (Exact Prime-83 Multiset-Anagram Union at `privW` and `d=4..7`, exact arbitrary-`P_0 in S_83` Cluster-1 4-map solver `H5+W1S+H1+H6 + E1 + W1[63:93)`, bracketed `d=0,3,8`, `no_adj=True`, `max_wlen=12`):
  1. **`ANAG_MIXED_3C` (`N1555` Part 1b reopening, `cap=400k`):** Both `MIXED_SP_PRE` (Space=PRE-STEP, Letter=POST-STEP) and `MIXED_LET_PRE` (Letter=PRE-STEP, Space=POST-STEP) across `V5/ALPH/EVEN/ETAO x TOP8 B x 6 rels x 28s` = **`10,752` rules**.
  2. **`ANAG_DEL1_3C` (`N1550` Part 2 reopening, `cap=500k`):** Delayed-by-1 `3-Class` (`P_{t+1} = P_t o U(cls(p_{t-1}))`) with exact 3-letter multiset-anagram union on `privW[0..2]` & `d=4..6` + same-class at `privW[3]` & `d=7`, across `V5/ALPH/EVEN/ETAO x TOP8 B x 6 rels x 28s` = **`5,376` rules**.
  3. **`ANAG_2PHASE_3C` (FIRST TIME EVER, `cap=400k`):** `2-Phase` Alternating-Space `3-Class` (`Space k` applies `B_{k % 2}`, both starting space-parities `ph0 in {0, 1}`, `d=0` Space pre-intersection, exact E1-anagram-sound) across `(B, B^-1)`, `(B, B^2)`, `(B, R^27 o B)` on `TOP8 V5` (`1,440`), all `20` ordered `TOP5` pairs on `V5` (`1,200`), and `(B, B^-1)/(B, B^2)` on `TOP8 ALPH` (`960`) = **`3,600` rules**.

## Mandatory Planted Calibrations (`3/3` PASS)
1. `CALIB1 DUAL MIXED_LETPRE ANAG`: **`old_strict=0, new_anag_union=1`** (confirms blind spot on anagrammed `E1/W1` and exact recovery).
2. `CALIB2 DEL1_3C ANAG`: `new_anag_del1=1` (recovers planted delayed-by-1 3-letter anagrammed `E1/W1` on `FARO_OUT`, arbitrary `P_0`).
3. `CALIB3 DIRECT 2PHASE 3C ANAG`: `status=1` (recovers planted `(MONGEAN_0, FARO_OUT)` `2-Phase` alternating-space `3-Class` with anagrammed `E1/W1`, all 4 isomorphs in phase mod 2).

## Results (`1200.5s` total)

| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `ANAG_MIX_SPPRE_V5` | `1,344` | `1,339` | `99.63%` | `0` | `5` | `67.9s` |
| `ANAG_MIX_LTPRE_V5` | `1,344` | `1,341` | `99.78%` | `0` | `3` | `45.2s` |
| `ANAG_MIX_SPPRE_ALPH` | `1,344` | `1,259` | `93.68%` | `0` | `85` | `53.3s` |
| `ANAG_MIX_LTPRE_ALPH` | `1,344` | `1,278` | `95.09%` | `0` | `66` | `55.1s` |
| `ANAG_MIX_SPPRE_EVEN` | `1,344` | `1,306` | `97.17%` | `0` | `38` | `66.7s` |
| `ANAG_MIX_LTPRE_EVEN` | `1,344` | `1,276` | `94.94%` | `0` | `68` | `50.9s` |
| `ANAG_MIX_SPPRE_ETAO` | `1,344` | `1,247` | `92.78%` | `0` | `97` | `63.5s` |
| `ANAG_MIX_LTPRE_ETAO` | `1,344` | `1,299` | `96.65%` | `0` | `45` | `61.7s` |
| `ANAG_DEL1_3C_V5` | `1,344` | `1,143` | `85.04%` | `0` | `201` | `127.7s` |
| `ANAG_DEL1_3C_ALPH` | `1,344` | `1,029` | `76.56%` | `0` | `315` | `67.7s` |
| `ANAG_DEL1_3C_EVEN` | `1,344` | `903` | `67.19%` | `0` | `441` | `77.1s` |
| `ANAG_DEL1_3C_ETAO` | `1,344` | `974` | `72.47%` | `0` | `370` | `93.3s` |
| `ANAG_2PH_POW_V5` | `1,440` | `1,296` | `90.00%` | `0` | `144` | `103.0s` |
| `ANAG_2PH_TOP5_V5` | `1,200` | `1,140` | `95.00%` | `0` | `60` | `36.6s` |
| `ANAG_2PH_POW_ALPH` | `960` | `845` | `88.02%` | `0` | `115` | `42.1s` |
| **Grand Total** | **`19,728`** | **`17,675`** | **`89.5935%`** | **`0`** | **`2,053`** | **`1200.5s`** |

## Scope & Revisit Conditions
- `2,053` capped rules remain strictly `UNKNOWN` (not excluded).
- Higher caps on `DEL1_3C`/`2PHASE_3C`, unbracketed `d=0,3,8`, non-`TOP8`/`TOP5` `B`s, period `>= 3` cyclic-space `3-Class`, and arbitrary unstructured `B in S_83` are outside this scope.
