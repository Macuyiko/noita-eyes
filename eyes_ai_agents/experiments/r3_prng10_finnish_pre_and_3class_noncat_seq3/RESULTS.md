# N1574 — `PRNG10` Finnish `K=29/30` `OMIT_PREV` & `K=29/37` `PRE-STEP` (`270,354/270,354 = 100%` NO) + `NONCAT237` & `PRNG10` Multi-Partition `3-Class` (`89,154/150,228` NO)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, `no_adj=True`, `max_wlen=12`.
  - **Part 1 — `PRNG10` (`3,297` LuaJIT 2.1 + 9 modern engine PRNG `B`s) Finnish `K=29/30` `OMIT_PREV` & `K=29/37` `PRE-STEP` (`270,354` rules).**
  - **Part 2 — `NONCAT237` (`237` programmer/Noita-keyword `B`s) Multi-Partition `3-Class` (`ALPH`, `EVEN`, `ETAO`, `FIN8V`, & `PRE-STEP V5`, bracketed `d=0,3,8`, `71,100` rules).**
  - **Part 3 — `PRNG10` Core Subset (`157` LuaJIT 2.1 / modern engine `B`s) `3-Class` (`PRE-STEP V5`, `ALPH`, `EVEN`, bracketed `d=0,3,8`, `79,128` rules).**
- **Calibrations (`3/3` PASS):**
  - `[CALIB1 PRNG10 FIN29 PRE ]`: `status=1`
  - `[CALIB2 NC237 3C_PRE V5  ]`: `status=1`
  - `[CALIB3 PRNG10 3C_ALPH   ]`: `status=1`

## Results (`3,913.7s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `PRNG10_FIN29_OMIT` | 72,534 | 72,534 | 100.00% | 0 | 0 | 198.6s |
| `PRNG10_FIN30_OMIT` | 65,940 | 65,940 | 100.00% | 0 | 0 | 120.8s |
| `PRNG10_FIN29_PRE` | 92,316 | 92,316 | 100.00% | 0 | 0 | 251.2s |
| `PRNG10_K37_PRE` | 39,564 | 39,564 | 100.00% | 0 | 0 | 297.9s |
| `NC237_3C_ALPH` | 14,220 | 12,497 | 87.88% | 0 | 1,723 | 299.1s |
| `NC237_3C_EVEN` | 14,220 | 12,377 | 87.04% | 0 | 1,843 | 307.3s |
| `NC237_3C_ETAO` | 14,220 | 12,728 | 89.51% | 0 | 1,492 | 234.1s |
| `NC237_3C_FIN8V` | 14,220 | 10,424 | 73.31% | 0 | 3,796 | 315.0s |
| `NC237_3C_PRE_V5` | 14,220 | 13,645 | 95.96% | 0 | 575 | 140.9s |
| `PRNG10_3C_PRE_V5` | 26,376 | 15,871 | 60.17% | 0 | 10,505 | 529.7s |
| `PRNG10_3C_ALPH` | 26,376 | 6,855 | 25.99% | 0 | 19,521 | 681.7s |
| `PRNG10_3C_EVEN` | 26,376 | 4,757 | 18.04% | 0 | 21,619 | 484.7s |
| **TOTAL** | **420,582** | **359,508** | **85.4787%** | **0** | **61,074** | **3,913.7s** |

## Takeaways & Scope Boundaries
- All `270,354/270,354` (`100.00%`, `0` CAP) `PRNG10` 2-Class Finnish `K=29/30` `OMIT_PREV` and `K=29/37` `PRE-STEP` rules are exact `NO`.
- Across `NONCAT237` `3-Class`, `61,671/71,100` (`86.74%`) are exact `NO` (`0` SAT), led by `NC237_3C_PRE_V5` (`95.96%`) and `NC237_3C_ETAO` (`89.51%`).
- `61,074` `3-Class` CAP rules (`9,429` in `NONCAT237`, `51,645` in `PRNG10` at lower cap) remain `UNKNOWN`; higher caps, unbracketed `d=0,3,8`, and arbitrary unstructured `B` remain outside scope.
