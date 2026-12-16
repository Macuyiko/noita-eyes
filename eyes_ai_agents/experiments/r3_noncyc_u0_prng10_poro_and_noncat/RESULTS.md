# N1594 — Non-Cyclic `U_0` Closure Across `4,432` `NONCAT237 + PRNG10 + Exact RS02 poro/gummikana` `B`s (`FIX_SP0`, `FIX_LAST`, `AFFINE`, `3-BLOCK`, `2-BLOCK`, `DUAL_RING`: `240,276/240,276 = 100.0000%` NO, `0` CAP)

## Motivation & Scope
- Closes the `CAT43`-only limitation of `N1534`, `N1547`, and `N1566` by pairing `6` strictly zero-repeat non-cyclic `U_0` families against `NONCAT237` (`237 B`), `PRNG10` (`3,297` LuaJIT 2.1 + 9 engine `B`s), and `PORO_HUMAN` (`898` exact `RS02 poro/gummikana` human-seed `B`s; deduplicated union `4,432` unique `B`s).
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Solver:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), **arbitrary `P_0 in S_83`**, Plain `K=27`, `no_adj=True`, `max_wlen=12`, `cap=150,000`.
- **Calibrations (`3/3` PASS):** `CALIB1 FIX_SP0 s27 + PRNG10[0] = 1`, `CALIB2 AFFINE + PORO[0] = 1`, `CALIB3 3-BLOCK + NC237[0] = 1`.

## Results (`597.7s`)
| Group | Scope | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `FIX_SP0_NC237_31S` | `FIX_SP0` (`31` zero-repeat `s in [26..56]`) x `NONCAT237` | `7,347` | `7,347` | `100.00%` | `0` | `0` | `29.6s` |
| `FIX_SP0_PRNG10_8S` | `FIX_SP0` (`8` core `s`) x `PRNG10` (`3,297 B`) | `26,376` | `26,376` | `100.00%` | `0` | `0` | `44.4s` |
| `FIX_SP0_PORO_16S` | `FIX_SP0` (`16` `s`) x `PORO_HUMAN` (`898 B`) | `14,368` | `14,368` | `100.00%` | `0` | `0` | `26.9s` |
| `FIX_LST_NC237_31S` | `FIX_LAST` (`31` `s in [26..56]`) x `NONCAT237` | `7,347` | `7,347` | `100.00%` | `0` | `0` | `10.2s` |
| `FIX_LST_PRNG10_8S` | `FIX_LAST` (`8` core `s`) x `PRNG10` (`3,297 B`) | `26,376` | `26,376` | `100.00%` | `0` | `0` | `42.0s` |
| `FIX_LST_PORO_16S` | `FIX_LAST` (`16` `s`) x `PORO_HUMAN` (`898 B`) | `14,368` | `14,368` | `100.00%` | `0` | `0` | `26.4s` |
| `AFFINE_NC237_24U` | `10` canonical zero-repeat affine `U_0` x `NONCAT237` | `2,370` | `2,370` | `100.00%` | `0` | `0` | `5.0s` |
| `AFFINE_PRNG10_8U` | `8` canonical zero-repeat affine `U_0` x `PRNG10` | `26,376` | `26,376` | `100.00%` | `0` | `0` | `82.2s` |
| `AFFINE_PORO_12U` | `10` canonical zero-repeat affine `U_0` x `PORO_HUMAN` | `8,980` | `8,980` | `100.00%` | `0` | `0` | `34.1s` |
| `3BLOCK_ALLB_8U` | `8` `3-Block` `U_0` x all `4,432` unique `B`s | `35,456` | `35,456` | `100.00%` | `0` | `0` | `85.5s` |
| `2BLOCK_ALLB_8U` | `8` `2-Block` `U_0` x all `4,432` unique `B`s | `35,456` | `35,456` | `100.00%` | `0` | `0` | `80.3s` |
| `DUALRNG_ALLB_8U` | `8` `Dual-Ring` `U_0` x all `4,432` unique `B`s | `35,456` | `35,456` | `100.00%` | `0` | `0` | `112.8s` |
| **Total** | | **`240,276`** | **`240,276`** | **`100.0000%`** | **`0`** | **`0`** | **`597.7s`** |

## Scope Boundary
Excludes all `240,276` tested non-cyclic `U_0` x `NONCAT237/PRNG10/PORO` arbitrary-`P_0` rules within Plain `K=27`, `no_adj=True, max_wlen=12` scope. `PRE-STEP`, `OMIT_PREV`, `max_adj_sp>=2`, untested non-cyclic `U_0`, and arbitrary unstructured `(U_0, B)` remain outside scope.
