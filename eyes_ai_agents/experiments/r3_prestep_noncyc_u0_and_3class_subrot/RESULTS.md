# N1547: `2-Class PRE-STEP` on Non-Cyclic `U_0` & First-Ever Non-83-Cycle Commuting `3-Class` XGAK

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Arbitrary-$P_0 \in S_{83}$ Plain `K=27`, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), `no_adj=True`, `max_wlen=12`:
  - **Part 1 (`2-Class PRE-STEP` step-first, emit-second on Non-Cyclic `U_0`, exact `ORD_PRE = U_0([1..26])`, `SP_PRE = {U_1[0]}`, `cap=200k`):**
    - `PRE_U0_FIX_SP0` (`[1..83)` x `81s` x `TOP8 B` = `648`)
    - `PRE_U0_FIX_LAST` (`[0..82)` x `81s` x `TOP8 B` = `648`)
    - `PRE_U0_ROTK27K26` (`[0..27)` & `[1..27)` x `51s` x all `43 B` = `2,193`)
    - `PRE_U0_DUAL_RING` (`(27|56), (1|26|56), (41|42)` x `TOP4 B` = `1,592`)
    - `PRE_U0_AFFINE_T4` (`(a*x+b) mod 83`, `a=2..82, b=0..82` x `TOP4 B` = `26,892`)
    - `PRE_U0_COMP_RS_B` (`R^s o B_a` & `B_a o R^s` x `TOP8 B` = `1,176`)
  - **Part 2 (First-Ever Non-83-Cycle Commuting `3-Class` XGAK, bracketed `d=0,3,8`, `cap=500k`):** Powers of a sub-deck cycle (`82`-cycle `[1..83)` fixing slot `0`, `82`-cycle `[0..82)` fixing slot `82`, `26`-cycle `[1..27)` rotating only letters) commute!
    - `3C_FIX_SP0_V5` (`TOP8` x `6` mod-82 rels x `28s` = `1,344`)
    - `3C_FIX_SP0_ALPH` (`TOP4` x `6` mod-82 rels x `28s` = `672`)
    - `3C_FIX_LAST_V5` (`TOP8` x `6` mod-82 rels x `28s` = `1,344`)
    - `3C_ROTK26_V5` (`TOP8` x `5` mod-26 rels x `25s` = `1,000`)
- **Total:** `37,509` completely 0%-tested arbitrary-$P_0$ rules (`196.3s`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations
- `CALIB PRE U0_AFF 5x+13 FO` (direct step-first): **`status=1`** (PASS)
- `CALIB PRE U0_FSP0 s17  M0` (direct step-first): **`status=1`** (PASS)
- `CALIB 3C_FIX_SP0 V5 FO` (`s0=35, s1=70 mod 82`): **`status=1`** (PASS)

## Results
| Family | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `PRE_U0_FIX_SP0` | 648 | 648 (100.00%) | 0 | 0 | 21.8s |
| `PRE_U0_FIX_LAST` | 648 | 648 (100.00%) | 0 | 0 | 2.5s |
| `PRE_U0_ROTK27K26` | 2,193 | 2,103 (95.90%) | 0 | 90 | 26.9s |
| `PRE_U0_DUAL_RING` | 1,592 | 1,592 (100.00%) | 0 | 0 | 4.1s |
| `PRE_U0_AFFINE_T4` | 26,892 | 26,892 (100.00%) | 0 | 0 | 66.4s |
| `PRE_U0_COMP_RS_B` | 1,176 | 1,176 (100.00%) | 0 | 0 | 3.5s |
| `3C_FIX_SP0_V5` | 1,344 | 1,344 (100.00%) | 0 | 0 | 38.6s |
| `3C_FIX_SP0_ALPH` | 672 | 672 (100.00%) | 0 | 0 | 7.8s |
| `3C_FIX_LAST_V5` | 1,344 | 1,344 (100.00%) | 0 | 0 | 17.1s |
| `3C_ROTK26_V5` | 1,000 | 1,000 (100.00%) | 0 | 0 | 7.6s |
| **Total (`N1547`)** | **37,509** | **37,419 (99.7601%)** | **0** | **90** | **196.3s** |

## Scope Boundaries / Revisit Conditions
- `90` `CAP` rules (all in `PRE_U0_ROTK27K26`) remain `UNKNOWN` (not excluded).
- All `4,360` non-83-cycle commuting `3-Class` rules achieved `100.00%` exact `NO` with `0` `CAP` (conditional on bracketed `d=0,3,8`).
- `OMIT_PREV`, double-space, unbracketed `d=0,3,8` in 3-Class, and other non-cyclic `U_0` remain outside scope.
