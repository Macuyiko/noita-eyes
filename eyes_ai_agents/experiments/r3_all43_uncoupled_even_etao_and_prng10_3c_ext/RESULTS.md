# N1590 — All `43/43` Catalog `B` x All `992` Uncoupled `(s0, s1)` on `EVEN_ODD` & `ETAOIN6` (`69,437/69,440 = 99.996%` NO) + `PRNG10` `3-Class` `FIN8V`, `Space-at-End`, & `ASCII-32` (`26,819/28,260` NO)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, bracketed `d=0,3,8`, `no_adj=True`, `max_wlen=12`, `cap=400k`.
  - **Part 1 — Complete All `43/43` Catalog `B` x All `992` Uncoupled Zero-Repeat `(s0, s1) in [26..57]^2 (s0 != s1)` on `EVEN_ODD` & `ETAOIN6`:** Remaining `35` catalog `B`s (completing `N1577`'s `TOP8`) x `992` pairs = `34,720` each (`69,440` rules).
  - **Part 2 — `PRNG10` (`157` LuaJIT 2.1 / modern engine `B`s) `3-Class` Extensions (`6 rels x 10 core s = 9,420` rules each):** `FIN8V` (`K=29`), `Space-at-End` (`j_sp=26`), and `ASCII-32` (`SP={0}, VOW={33,37,41,47,53}`).
- **Calibrations (`3/3` PASS):**
  - `[CALIB1 UNCOUP EVEN P2REV  ]`: `status=1`
  - `[CALIB2 PRNG10 FIN8V LJ42  ]`: `status=1`
  - `[CALIB3 PRNG10 ASC32 LJ42  ]`: `status=1`

## Results (`2,094.4s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `UNCOUP_ZR_EVEN_REM35` | 34,720 | 34,718 | 99.99% | 0 | 2 | 676.9s |
| `UNCOUP_ZR_ETAO_REM35` | 34,720 | 34,719 | 100.00% | 0 | 1 | 834.2s |
| `PRNG10_3C_FIN8V_CORE` | 9,420 | 7,979 | 84.70% | 0 | 1,441 | 289.4s |
| `PRNG10_3C_SP26_V5_CORE` | 9,420 | 9,420 | 100.00% | 0 | 0 | 118.2s |
| `PRNG10_3C_ASC32_V5_COR` | 9,420 | 9,420 | 100.00% | 0 | 0 | 127.0s |
| **TOTAL** | **97,700** | **96,256** | **98.5220%** | **0** | **1,444** | **2,094.4s** |

## Takeaways & Scope Boundaries
- Combined with `N1577`, `N1580`, and `N1589`, **all `43/43` catalog `B`s x all `992` uncoupled zero-repeat `(s0, s1) in [26..57]^2 (s0 != s1)` across ALL FOUR canonical `K=27` `3-Class` partitions (`VOWELS_5`, `ALPH_HALVES`, `EVEN_ODD`, `ETAOIN6`) is now `170,618 / 170,624` (`99.9965%`) exact `NO`, `0` SAT, only `6` CAP!**
- `PRNG10` `3-Class` `Space-at-End` (`9,420/9,420`) and `ASCII-32` (`9,420/9,420`) are `100.00%` exact `NO` (`0` CAP), and `PRNG10` `FIN8V` is `84.70%` (`7,979/9,420`) exact `NO` (`0` SAT).
- `1,444` CAP rules (`1,441` in `PRNG10_3C_FIN8V`, `3` in `UNCOUP_ZR`) remain `UNKNOWN`; unbracketed `d=0,3,8`, `PRNG10` seeds beyond the `157`-`B` subset, and arbitrary unstructured `B` remain outside scope.
