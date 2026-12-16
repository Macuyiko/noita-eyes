# `N1811` — Three Brand-New `26`-op Self-Organizing State-Machine Families (`M=3,4` Space-Toggled, Period-5 Time-Clocked, & `100.00%` Word-Length-Cut / Skip-Short) + High-Cap (`10M`) `NONROT64` Closure (`20,831 / 21,056 = 98.9314%` Exact `NO`, `0` cSAT!)

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Shared-$P_0$ coupled `W1[1:96) + E2[1:106)` deterministic-replay solver (`W1[1:25) == E2[1:25)` exact shared $P_{25}$ + lockstep `H5` + deterministic `W1S/H6/H1` bijection intersection + `ex_emit` + `prop_singletons` + `intersect_rhs` + exact dual-word-length `sp_same` & sound `can_sync_wl` lookahead for `mode=2`), `K=27`, `no_adj=True`, `max_wlen=12`, zero header/stutter assumptions.
- **Four Slices (`21,056` rules total):**
  1. `P1_26OP_TOG34_B300_4M` (`4,800` rules `@4M`): First-ever `M=3, 4` Space-Toggled `{MTF(p), Swap(p, 0)}` (Letter-Stride schedules + `{B, B^{-1}}` alternating Space shuffles) $\times$ `B300` (`NA26 + NC194 + NEW80`).
  2. `P2_26OP_P5_B300_4M` (`4,800` rules `@4M`): First-ever Period-5 Time-Clocked (`pos % 5`) `{MTF(p), Swap(p, 0)}` (`NOITA`/`MAGIC`/`01234`/`041` Space cut patterns + `4` Period-5 Letter-Stride schedules) $\times$ `B300`.
  3. `P3_26OP_WLEN_B300_4M` (`4,800` rules `@4M`): First-ever Word-Length-Cut (`B o R^{c*wl}`, $c \in \{1, 2, 41\}$) & Skip-Short (`wl < 4 -> R^s`, `wl >= 4 -> B`) Space Shuffles with `{MTF(p), Swap(p, 0)}` $\times$ `B300` (exact mismatched-`wl` tracking across `H5/W1S/H6/H1`).
  4. `P4_26OP_NONROT64_10M` (`6,656` rules `@10M`): High-cap (`10M`) deep closure of all `1,123` `N1808` CAPs of `{MTF(p), Swap(p, 0), Swap(p, 26), Move-to-Y13(p)} o NONROT64` (`53` zr `AGL(1,83)` + `11` zr `NA26`) $\times$ `NA26`.

## Mandatory Direct Planted Arbitrary-$P_0$ Calibrations (`4/4` PASS)
1. `CALIB1 MTF_TOG3_STRIDE` (`M=3` Space-Toggled `MTF(p) o {R^27, R^35, R^41}`, `MONGEAN_0`): `status=1` (PASS)
2. `CALIB2 SWAP0_P5_NOITA` (Period-5 `NOITA` Space Shuffle + `Swap(p, 0) o R^28`): `status=1` (PASS)
3. `CALIB3 MTF_WLEN_CUT` (Word-Length-Cut `B o R^{wl}` + `MTF(p) o R^28`, `MONGEAN_0`): `status=1` (PASS)
4. `CALIB4 SWAP0_WLEN_SKIP4` (Mismatched-`wl` entry `wl_W=4 != wl_E=5`, Skip-Short `wl < 4 -> R^28, wl >= 4 -> MILK_FWD` + `Swap(p, 0)`): `status=1` (PASS)

## Exact Results (`3,553.6s` total, ZERO `cSAT`)

| Slice | Family & Parameter Grid | Rules | Exact `NO` | `% NO` | `cSAT` | `CAP` (`UNKNOWN`) | Wall |
|---|---|---:|---:|---:|---:|---:|---:|
| `P1_26OP_TOG34_B300_4M` | `M=3, 4` Space-Toggled `{MTF, Swap(p,0)}` $\times$ `B300` (`@4M`) | 4,800 | **4,655** | **96.98%** | **0** | 145 | 863.6s |
| `P2_26OP_P5_B300_4M` | Period-5 Time-Clocked `{MTF, Swap(p,0)}` $\times$ `B300` (`@4M`) | 4,800 | **4,797** | **99.94%** | **0** | 3 | 455.4s |
| `P3_26OP_WLEN_B300_4M` | Word-Length-Cut & Skip-Short Space `{MTF, Swap(p,0)}` $\times$ `B300` (`@4M`) | 4,800 | **4,800** | **100.00%** | **0** | **0** | 222.9s |
| `P4_26OP_NONROT64_10M` | `{MTF, Swap(p,0/26), MTY13} o NONROT64` $\times$ `NA26` (`@10M`, `+1,046/1,123` `N1808` CAPs closed!) | 6,656 | **6,579** | **98.84%** | **0** | 77 | 1,935.3s |
| **Grand Total** | **All 4 Slices (`ZERO cSAT`)** | **21,056** | **20,831** | **98.9314%** | **0** | **225** | **3,553.6s** |

## Scope & Revisit Condition
- **Excluded (model-conditional):** `20,831 / 21,056 (98.9314%)` exact `NO` rules with `0` `cSAT`, including **`100.0000%` (`4,800 / 4,800`, `0` CAP)** closure of Word-Length-Cut & Skip-Short `{MTF, Swap(p,0)} x B300`, **`99.94%`** (`4,797/4,800`, `3` CAP) Period-5 Time-Clocked `{MTF, Swap(p,0)} x B300`, **`96.98%`** `M=3, 4` Space-Toggled `{MTF, Swap(p,0)} x B300`, and **`98.84%`** (`+1,046/1,123` `N1808` CAPs closed) `{MTF, Swap(p,0/26), MTY13} o NONROT64`.
- **Unresolved (`UNKNOWN`):** `225` `CAP` rules (`145` `TOG3/4`, `3` `P5`, `77` `NONROT64`).
- **Revisit:** Reopen `225` `CAP`s at higher budget (`20M+`), or test `no_adj=False`, `K != 27`, arbitrary unstructured `B`, or non-right-action mechanisms.
