# N1548: `2-Class PRE-STEP` on Finnish `K=29/30`, `K=37`, `OMIT_PREV`, `N1501` PRNG, & All `3,403` `swap(a,b)` / Block-Swap `B`s

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Arbitrary-$P_0 \in S_{83}$ `2-Class PRE-STEP` (`step-first, emit-second`: `P <- P o U(p); ct = P[p]`), exact PRE-STEP shifted-mask gauge (`ORD_PRE = {(p+s) mod 83}`, `SP_PRE = {B[0]}` for Plain or `{B[0], B[1]}` for `OMIT_PREV`), Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), `no_adj=True`, `max_wlen=12`:
  - **Part 1 (`PRE_280B` on Finnish `K=29/30`, `K=37`, and `K=27 OMIT_PREV`, `cap=200k`):** All `43` catalog `B` + `237` `NONCAT237` `B` (`280 B`) across `K=29` (`26s [29..54]` = `7,280`), `K=30` (`24s [30..53]` = `6,720`), `K=37` (`10s [37..46]` = `2,800`), and `K=27 OMIT_PREV` (`22` viable OMIT strides = `6,160`).
  - **Part 2 (`PRE_N1501_BASE_32S`, `cap=150k`):** `3,728` unique `N1501` base-word Noita/Finnish/Hermetic keyword-seeded PRNG `B`s (`PY_STR, PMB/PMF/MSVC12/MT/PY on fnv1a, PMB/MT on djb2`) x all `32` zero-repeat strides `[26..57]` = `119,296` rules.
  - **Part 3 (`PRE_SWP_BSWP_32S`, `cap=150k`):** All `3,403` single swaps `swap(a,b)` + `453` disjoint block swaps (`3,856 B`) x all `32` zero-repeat strides `[26..57]` = `123,392` rules.
- **Total:** `265,648` completely 0%-tested arbitrary-$P_0$ `PRE-STEP` rules (`368.1s`).

## Mandatory Planted Arbitrary-$P_0$ Direct-Step-First Calibrations
- `CALIB PRE FINNISH K30 M0 s35` (real Finnish slots `27, 28, 29`): **`status=1`** (PASS)
- `CALIB PRE OMIT_PREV FO s13` (direct step-first + `OMIT_PREV` emitter): **`status=1`** (PASS)
- `CALIB PRE swap(13,41) s27`: **`status=1`** (PASS)

## Results
| Family | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `PRE_280B_K29_FIN` (`280 B` x `26s`) | 7,280 | 7,280 (100.00%) | 0 | 0 | 35.9s |
| `PRE_280B_K30_FIN` (`280 B` x `24s`) | 6,720 | 6,720 (100.00%) | 0 | 0 | 16.3s |
| `PRE_280B_K37_ALN` (`280 B` x `10s`) | 2,800 | 2,800 (100.00%) | 0 | 0 | 17.8s |
| `PRE_280B_K27_OMT` (`280 B` x `22s`) | 6,160 | 6,160 (100.00%) | 0 | 0 | 29.3s |
| `PRE_N1501_BASE_32S` (`3,728 B` x `32s`) | 119,296 | 119,296 (100.00%) | 0 | 0 | 220.5s |
| `PRE_SWP_BSWP_32S` (`3,856 B` x `32s`) | 123,392 | 123,392 (100.00%) | 0 | 0 | 48.0s |
| **Total (`N1548`)** | **265,648** | **265,648 (100.0000%)** | **0** | **0** | **368.1s** |

## Scope Boundaries / Revisit Conditions
- `0` `CAP`s across all `265,648` tested arbitrary-$P_0$ `PRE-STEP` rules.
- Double-space, case-expanded `N1501` under `PRE-STEP`, `K > 37`, and arbitrary unstructured `B` remain outside scope.
