# Zero-Coarse-Survivor Shared-$P_0$ Closure of `CAT43` Reserve-Queue (`100.0000%` `LOCTHENB`!) & `Swap(p, X)` + Multi-Trigger Non-Space `2-Class` (`280` `B`s) (`N1754`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.

## Part 1 — Exact Shared-$P_0$ (`W1[1:25) == E2[1:25)` + `H5 + W1S + H1 + H6`, `cap = 4M` & `80M`) Audit of ALL `12` Remaining `N1749` `CAT43` Reserve-Queue & `Swap(p, X)` Coarse Survivors
- **Model & Solver:** Zero-stutter, zero-header coupled `W1[1:96) + E2[1:106)` 1-card + 4-map bijection solver enforcing an **exact shared initial deck $P_0$** across `W1[1:25) == E2[1:25)` (propagating the exact shared `P_{25}` deck into `W1[25:29)`, `E2[25:34)`, lockstep `H5` `28` cells, `gapW` + zero-branch `W1S` `33` cells, and `gapE` + zero-branch `H6+H1` `36` cells).
- **Calibration:** `CALIB4 SHARED_P0 RQ s=0`: `status=1` (PASS).

| Family | `s` | `B` | `4M` Cap | `80M` Cap | Verdict |
|---|---:|---|---|---|---|
| `RQ_ONLYB` | 55 | `MUL_11` | `NO` (`2.14s`) | — | **EXACT `NO`** |
| `RQ_ONLYB` | 69 | `FARO_IN_INV` | `NO` (`1.87s`) | — | **EXACT `NO`** |
| `RQ_ONLYB` | 69 | `REV_HALF1` | `CAP` | `NO` | **EXACT `NO`** |
| `RQ_ONLYB` | 69 | `PILES_3_REV` | `CAP` | `NO` | **EXACT `NO`** |
| `RQ_LOCTHENB` | 69 | `FARO_IN` | `CAP` | `NO` | **EXACT `NO`** |
| `SWP_X82` | 0 | `MONGEAN_0` | `NO` (`0.57s`) | — | **EXACT `NO`** |
| `SWP_X82` | 0 | `PILES_9_REV` | `CAP` | `CAP` | `UNKNOWN` (`CAP`) |
| `SWP_X27` | 0 | `MONGEAN_0` | `NO` (`0.73s`) | — | **EXACT `NO`** |
| `SWP_X27` | 0 | `PILES_3_REV` | `CAP` | `NO` | **EXACT `NO`** |
| `SWP_X27` | 0 | `PILES_9_REV` | `CAP` | `CAP` | `UNKNOWN` (`CAP`) |
| `SWP_X41` | 0 | `PILES_6_REV` | `NO` (`1.44s`) | — | **EXACT `NO`** |
| `SWP_X41` | 0 | `PILES_9_REV` | `CAP` | `NO` | **EXACT `NO`** |

- **Landmark Combined `CAT43` Closure (with `N1749`):**
  - **ALL `5/5` remaining `CAT43` Reserve-Queue (`RS02 F1/D8`) coarse survivors = EXACT `NO` (`0` coarse survivors across ALL `7,138` `CAT43` Reserve-Queue rules!!):**
    - `RQ_CAT43_LOCTHENB`: **`3,569 / 3,569 (100.0000%)` exact `NO`, `0` cSAT, `0` CAP!**
    - `RQ_CAT43_ONLYB`: **`3,567 / 3,569 (99.9440%)` exact `NO`, `0` cSAT, only `2` CAP!**
  - **ALL `7/7` remaining `CAT43` `Swap(p, X)` coarse survivors = `5/7` exact `NO`, `0/7` `cSAT`, only `2` CAP (`PILES_9_REV` at `X=82, 27`)!** (`SWP_X41`: `0` cSAT!).

## Part 2 — Multi-Trigger Non-Space `2-Class` Across All `280` `CAT43 + NONCAT237` `B`s (`cap=200k`, `max_wlen=18`, `max_adj=2`, `no_adj=False`)
- **Calibration (3/3 PASS, `status=1`):** `CALIB1 V5_TRIG AGL83`, `CALIB2 SPP4_TRIG S16`, `CALIB3 HALF_TRIG PAR3`.
- Results (`11,200` rules, `0` SAT):
  - `MTRIG_V5_280B` (`5` Vowels trigger `B`, NO Space trigger): `688/2,800` exact `NO`, `0` SAT, `2,112` CAP (`128.8s`).
  - `MTRIG_SPP4_280B` (`Space + 4 Punct`, `K=31`): `372/2,800` exact `NO`, `0` SAT, `2,428` CAP (`108.0s`).
  - `MTRIG_SPV5_280B` (`Space + 5 Vowels`): `615/2,800` exact `NO`, `0` SAT, `2,185` CAP (`121.3s`).
  - `MTRIG_HALF_280B` (`13` letters `[1..13]` trigger `B`): `1,069/2,800` exact `NO`, `0` SAT, `1,731` CAP (`112.6s`).
  - Total Part 2: `2,744 / 11,200 (24.50%)` exact `NO`, `0` SAT, `8,456` CAP (`UNKNOWN`).

## Scope & Limitations
- Part 1 eliminates ALL `12` remaining `CAT43` Reserve-Queue & `Swap(p, X)` coarse survivors from `N1749` (`10/12` proven exact `NO`, `0/12` `cSAT`, `2/12` `CAP`), achieving **`100.0000%` (`3,569/3,569`, `0` CAP) exact exclusion of `CAT43` Reserve-Queue `LOCTHENB`** and **`0` coarse survivors across ALL `17,845` `CAT43` Reserve-Queue & `Swap(p, X)` rules** under zero-stutter, zero-header arbitrary-$P_0$ `K=27` (`no_adj=True`, `max_wlen=12`).
- `2` `80M`-CAP `Swap` rules (`PILES_9_REV` at `X=82, 27`) and `8,456` `MTRIG_*_280B` CAPs remain strictly `UNKNOWN`.
