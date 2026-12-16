# N1576 — `3-Class` Combined Double-Space + Unbounded Word-Length (`6,093/6,624 = 91.98%` NO) & Complete Continuous Zero-Repeat Alphabet Closure `K in {28, 31, 32, 34, 35, 36}` (`494,704/494,704 = 100.0000%` NO)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`.
  - **Part 1 — `3-Class` Combined Double-Space (`max_adj_sp=2`, `no_adj=False`) AND Unbounded Word-Length (`max_wlen=0`):** Directly combines double spaces (User Request #5) with unbounded Finnish/English compound words inside `3-Class XGAK` across `VOWELS_5`, `ALPH_HALVES`, `EVEN_ODD`, `ETAOIN6` (`K=27`, `28s`), and `FIN8V` (`K=29`, `26s`) x `TOP8 B` x `6 rels` (`6,624` rules, bracketed `d=0,3,8`, `cap=500k`).
  - **Part 2 — Continuous Zero-Repeat Alphabet-Size Closure for All Remaining `K in {28, 31, 32, 34, 35, 36}` (`112` `(K, s)` pairs across `s in [K..83-K]`):**
    - `K28_36_ALL3577_PLAIN`: all `3,577 B` (`Cat43 + NonCat237 + PRNG10` LuaJIT2.1/9 engines) x `112` `(K, s)` = `400,624` rules (`cap=150k`).
    - `K28_36_280B_PRE`, `K28_36_280B_UNB0`, `K28_36_280B_ZFREE`: `280 B` (`Cat43 + NonCat237`) x `112` `(K, s)` = `31,360` rules each (`94,080` total).
- **Calibrations (`3/3` PASS, incl. DUAL proof):**
  - `[CALIB1 DUAL 3C_V5 DS+UNB]`: `old_strict=0, new_ds_unb0=1` (real double spaces + 15-letter compound word)
  - `[CALIB2 K=31 Plain LJ42  ]`: `status=1`
  - `[CALIB3 K=35 PRE-STEP FO ]`: `status=1`

## Results (`2,680.5s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `3C_DS_UNB0_V5` | 1,344 | 1,309 | 97.40% | 0 | 35 | 49.9s |
| `3C_DS_UNB0_ALPH` | 1,344 | 1,291 | 96.06% | 0 | 53 | 54.9s |
| `3C_DS_UNB0_EVEN` | 1,344 | 1,288 | 95.83% | 0 | 56 | 57.3s |
| `3C_DS_UNB0_ETAO` | 1,344 | 1,250 | 93.01% | 0 | 94 | 61.8s |
| `3C_DS_UNB0_FIN8V` | 1,248 | 955 | 76.52% | 0 | 293 | 64.5s |
| `K28_36_ALL3577_PLAIN` | 400,624 | 400,624 | 100.00% | 0 | 0 | 2,143.8s |
| `K28_36_280B_PRE` | 31,360 | 31,360 | 100.00% | 0 | 0 | 164.0s |
| `K28_36_280B_UNB0` | 31,360 | 31,360 | 100.00% | 0 | 0 | 0.8s |
| `K28_36_280B_ZFREE` | 31,360 | 31,360 | 100.00% | 0 | 0 | 0.8s |
| **TOTAL** | **501,328** | **500,797** | **99.8941%** | **0** | **531** | **2,680.5s** |

## Takeaways & Scope Boundaries
- Together with prior `K=27, 29, 30, 33, 37, 38, 39, 40, 41` sweeps, **every single integer zero-repeat alphabet size `K in [27..41]` (`41 = (83-1)/2`) is now `100.0000%` closed (`0` SAT, `0` CAP)** across all `3,577 B` (`Plain`) and `280 B` (`PRE-STEP`, `max_wlen=0`, and zero-prior `ZFREE`) over all zero-repeat strides `s in [K..83-K]`.
- Combined `3-Class` double-space + unbounded word-length is `91.98%` (`6,093/6,624`) exact `NO` (`0` SAT), led by `V5` (`97.40%`), `ALPH` (`96.06%`), and `EVEN` (`95.83%`).
- `531` `3-Class` CAP rules remain `UNKNOWN`; unbracketed `d=0,3,8`, `max_adj_sp >= 3`, and arbitrary unstructured `B` remain outside scope.
