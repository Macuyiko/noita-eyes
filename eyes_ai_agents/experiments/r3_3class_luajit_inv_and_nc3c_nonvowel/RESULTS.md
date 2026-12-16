# N1545: Noita LuaJIT 2.1 / Modern PRNG `B + B^{-1}` in `3-Class VOWELS_5` & First-Ever Non-Commuting Non-Vowel `3-Class`

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Arbitrary-$P_0 \in S_{83}$ Plain `K=27`, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), bracketed `E1/W1` boundary spaces (`d=0,3,8`), `max_wlen=12`, `28` base strides (`[29..54] U {27, 56}`), `node_cap=500,000`:
  - **Part 1 (`3C_LUAJIT_PRNG_V5`):** `145` unique pull (`B`) & scatter (`B^{-1}`) permutations from Noita LuaJIT 2.1 (`seeds 0..15, 42, 83, 1337, 20201015` + top 15 Noita/Finnish keywords), `xoshiro256**`, `PCG32`, `PM_FLR`, and `MT19937` x `6` natural `(s0,s1)` relations x `28` strides = **`24,360` rules** (`vr<=3, cr<=5`).
  - **Part 2 (`NC3C_NONVOWEL` — First-Ever Non-Commuting `3-Class` on `ALPH_HALVES`, `EVEN_ODD`, `ETAOIN6`, zero-commutation direct store `MAX_AE=14,000`):**
    - `NC3C_SWP_*`: `U_1 = R^{s1} o swap(0, j)` (`7` `j` x `5` rels x `28s`, `MONGEAN_0`) = `980` rules each x `3` = `2,940` rules.
    - `NC3C_SUB_*`: `U_1` = `10` sub-deck rotations (`FIX_SP0`, `ROT_K26`, `ROT_K27`) x `TOP2 B` x `28s` = `560` rules each x `3` = `1,680` rules.
- **Total:** `28,980` completely 0%-tested arbitrary-$P_0$ 3-Class rules (`813.4s`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations
- `CALIB 3C_V5 INV(LJ:noita) s27`: **`status=1`** (PASS)
- `CALIB NC3C_ALPH SWP13 FO` (non-commuting `U_1 = R^{70} o swap(0,13)`): **`status=1`** (PASS)

## Results
| Family | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `3C_LUAJIT_PRNG_V5` (`145` `B + B^{-1}` x `6` x `28s`) | 24,360 | 24,360 (100.00%) | 0 | 0 | 347.8s |
| `NC3C_SWP_ALPH` | 980 | 966 (98.57%) | 0 | 14 | 88.5s |
| `NC3C_SUB_ALPH` | 560 | 536 (95.71%) | 0 | 24 | 37.9s |
| `NC3C_SWP_EVEN` | 980 | 690 (70.41%) | 0 | 290 | 96.8s |
| `NC3C_SUB_EVEN` | 560 | 475 (84.82%) | 0 | 85 | 58.7s |
| `NC3C_SWP_ETAO` | 980 | 560 (57.14%) | 0 | 420 | 114.9s |
| `NC3C_SUB_ETAO` | 560 | 186 (33.21%) | 0 | 374 | 68.9s |
| **Total (`N1545`)** | **28,980** | **27,773 (95.84%)** | **0** | **1,207** | **813.4s** |

## Scope Boundaries / Revisit Conditions
- `1,207` `CAP` rules (all in Part 2 non-commuting non-vowel `3-Class`) remain `UNKNOWN` (not excluded).
- `3C_LUAJIT_PRNG_V5` achieved `100.00%` exact `NO` with `0` `CAP` across all `24,360` rules.
- Unbracketed `d=0,3,8`, `OMIT_PREV`, non-tested PRNG seeds, and arbitrary non-commuting `(U_1, U_sp)` remain outside scope.
