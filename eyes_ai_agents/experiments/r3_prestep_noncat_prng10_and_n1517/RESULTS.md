# N1546: `2-Class PRE-STEP` (Step-First, Emit-Second) Across Non-Catalog Engine PRNG (`B` & `B^{-1}`), Physical/Möbius, and Keyword `B`s

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Motivation:** Under `PRE-STEP` (`P <- P o U(p); ct = P[p]`), the effective space slot shifts to `(B[0] - s) mod 83` and the effective space shuffle conjugates to `R^{-s} o B o R^s`, so prior post-step sweeps on non-catalog `B`s did not cover `PRE-STEP`.
- **Model:** Arbitrary-$P_0 \in S_{83}$ Plain `K=27`, exact PRE-STEP shifted-mask gauge (`SP_PRE={B[0]}`, `ORD_PRE={(p+s) mod 83 : p in 1..26}`), Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), `no_adj=True`, `max_wlen=12`, `node_cap=150,000`, across ALL `32` zero-repeat strides `[26..57]`:
  1. `PRE_PRNG10_32S`: `3,297` engine/modern PRNG `B`s (incl. Noita LuaJIT 2.1, `minstd_rand`, `PCG32`, `SplitMix64`, `xoshiro256**`, `Mulberry32`, `glibc rand`, `Java Random`, `xorshift32/64*`) x `32s` = `105,504` rules.
  2. `PRE_INV_PRNG10_32S`: `3,297` Scatter inverses `B^{-1}` of `PRNG10` x `32s` = `105,504` rules (joint `PRE-STEP` + Scatter!).
  3. `PRE_NONCAT237_32S`: `474` Pull+Scatter `NONCAT237` `B`s x `32s` = `15,168` rules.
  4. `PRE_PHYS_MOB_KW_32S`: `2,874` physical/grid/Möbius/$\mathbb{F}_{83}$/RC4/SwapChain/KeyedCol/HashSort `B`s x `32s` = `91,968` rules.
- **Total:** `318,144` completely 0%-tested arbitrary-$P_0$ `PRE-STEP` rules (`787.7s`).

## Mandatory Planted Arbitrary-$P_0$ Direct-Step-First Calibrations
- `CALIB PRE LUAJIT42 s27`: **`status=1`** (PASS)
- `CALIB PRE SCAT RC4:noita s35` (direct step-first + scatter emitter): **`status=1`** (PASS)

## Results
| Family | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `PRE_PRNG10_32S` (`3,297 B` x `32s`) | 105,504 | 105,504 (100.00%) | 0 | 0 | 307.4s |
| `PRE_INV_PRNG10_32S` (`3,297 B^{-1}` x `32s`) | 105,504 | 105,504 (100.00%) | 0 | 0 | 284.1s |
| `PRE_NONCAT237_32S` (`474 B/B^{-1}` x `32s`) | 15,168 | 15,168 (100.00%) | 0 | 0 | 23.5s |
| `PRE_PHYS_MOB_KW_32S` (`2,874 B` x `32s`) | 91,968 | 91,968 (100.00%) | 0 | 0 | 172.5s |
| **Total (`N1546`)** | **318,144** | **318,144 (100.0000%)** | **0** | **0** | **787.7s** |

## Scope Boundaries / Revisit Conditions
- `0` `CAP`s across all `318,144` arbitrary-$P_0$ `PRE-STEP` rules.
- `OMIT_PREV`, double-space, `K != 27`, `N1501`/`N1517` under `PRE-STEP`, and arbitrary unstructured `B` remain outside scope.
