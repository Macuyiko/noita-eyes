# N1531: Uncoupled `(s_0 != s_1)` & PRE-STEP Non-Vowel Commuting 3-Class XGAK

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Arbitrary-$P_0 \in S_{83}$ Plain `K=27` (`space={0}`, letters `[1..26]`) commuting 3-Class XGAK (`U_c0 = R^{s0}, U_c1 = R^{s1}, U_sp = B`), evaluated with the Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + W1[63:93)`), bracketed `E1/W1` boundary spaces (`d=0,3,8`), `max_wlen=12`, full 83-entry dedup, `node_cap=500,000`:
  - **Part 1 (`UNCOUPLED`):** All `26 x 25 = 650` ordered uncoupled stride pairs `(s_0 != s_1)` in `[29..54]^2` across `TOP4` flagship `B` (`MONGEAN_0, FARO_OUT, REV, PILES_3_FWD`) x `{ALPH_HALVES [1..13], EVEN_ODD [2,4..26], ETAOIN6}` (`r0_max=r1_max=6`) = `7,800` rules.
  - **Part 2 (`PRE-STEP` step-first, emit-second):** Exact PRE-STEP shifted-mask gauge (`SP={B[0]}`, `C1=C1+s1`, `C0=C0+s0`) across `TOP8` catalog `B` (`MONGEAN_0, FARO_OUT, FARO_IN, MILK_FWD, REV, REV_HALF0, PILES_3_FWD, PILES_4_FWD`) x `6` natural `(s0,s1)` relations (`(s,0),(0,s),(s,2s),(s,-s),(s,s+1),(s,s-1)`) x `26` base strides `[29..54]` x `{ALPH_HALVES, EVEN_ODD, ETAOIN6, SCRABBLE_1PT}` (`r0_max=6, r1_max=6`; `SCRABBLE_1PT` `r0_max=5, r1_max=6`) = `4,992` rules.
- **Total:** `12,792` previously untested arbitrary-$P_0$ rules (`259.7s`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations
- `CALIB UNCOUP ALPH 31/47 REV` (`rng=1531`): **`status=1`** (PASS)
- `CALIB PRE_ST ETAO 35/70 FO` (direct step-first emitter): **`status=1`** (PASS)

## Results
| Family | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `UNCOUP_ALPH_T4` (`650` uncoupled pairs x `TOP4`) | 2,600 | 2,600 (100.00%) | 0 | 0 | 68.7s |
| `UNCOUP_EVEN_T4` (`650` uncoupled pairs x `TOP4`) | 2,600 | 2,600 (100.00%) | 0 | 0 | 46.4s |
| `UNCOUP_ETAO_T4` (`650` uncoupled pairs x `TOP4`) | 2,600 | 2,600 (100.00%) | 0 | 0 | 56.2s |
| `PRE_ALPH_T8` (`TOP8` x `6` rels x `26s`) | 1,248 | 1,248 (100.00%) | 0 | 0 | 22.8s |
| `PRE_EVEN_T8` (`TOP8` x `6` rels x `26s`) | 1,248 | 1,248 (100.00%) | 0 | 0 | 17.6s |
| `PRE_ETAO_T8` (`TOP8` x `6` rels x `26s`) | 1,248 | 1,248 (100.00%) | 0 | 0 | 21.0s |
| `PRE_SCRA_T8` (`TOP8` x `6` rels x `26s`) | 1,248 | 1,246 (99.84%) | 0 | 2 | 27.0s |
| **Total (`N1531`)** | **12,792** | **12,790 (99.98%)** | **0** | **2** | **259.7s** |

## Scope Boundaries / Revisit Conditions
- The `2` `CAP` rules on `PRE_SCRA_T8` remain `UNKNOWN` (not excluded).
- Exclusions are conditional on the bracketed `E1/W1` `d=0,3,8` space assumption, class run bounds (`r0_max, r1_max`), `max_wlen=12`, and the tested `(B, s0, s1)` grids. Unbracketed `d=0,3,8`, strides outside `[29..54]`, `OMIT_PREV`, non-`TOP4`/`TOP8` `B`, and arbitrary partitions remain outside scope.
