# N1579 — Count-Triggered Accumulator Reset (`RS02 R1/R4`, `T=3..8`: `16,512/16,512 = 100%` NO), Canonical `D3/D9` Elementary Moves in `3-Class V5` (`28,980/28,980 = 100%` NO), & All `3,403` `REV_SLICE` in `PRE-STEP` & `OMIT_PREV` (`183,762/183,762 = 100%` NO)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, `K=27`, `no_adj=True`, `max_wlen=12`.
  - **Part 1 — Count-Triggered Accumulator Reset (`RS02 R1/R4`):** Letters step by `R^s` and increment `cnt += 1`; Space fires `B` and resets `cnt = 0`; whenever `cnt == T` (`T in {3, 4, 5, 6, 7, 8}`) inside a word, fires `U_trig in {B, R^s o B}` and resets `cnt = 0` (all shared starting `cnt_0 in [0..T-1]` at pos `25` enumerated, zero `d=0,3,8` pinning, `CAT43 B x 32s [26..57]`, `cap=200k`: `16,512` rules).
  - **Part 2 — Canonical `RS02 D3/D9` Elementary Moves in `3-Class VOWELS_5`:** All `483` unique `swap(i,82)`, `swap(0,j)`, `rev_slice(0..k)`, `rev_slice(k..82)`, `slide(0->k)`, `slide(k->0)` x `6 rels` x `10 core strides` (`28,980` rules, bracketed `d=0,3,8`, `cap=300k`).
  - **Part 3 — All `3,403` Elementary `REV_SLICE(a..b)` (`0 <= a < b < 83`) in `2-Class PRE-STEP` (`32s [26..57]`: `108,896` rules) and `OMIT_PREV` (`22` viable strides: `74,866` rules, `cap=150k`).**
- **Calibrations (`3/3` PASS):**
  - `[CALIB1 COUNT_TRIG T=4 FO ]`: `status=1`
  - `[CALIB2 3C_V5 swap(5,82)  ]`: `status=1`
  - `[CALIB3 REVSLICE PRE-STEP ]`: `status=1`

## Results (`476.7s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `COUNT_TRIG_B_CAT43` | 8,256 | 8,256 | 100.00% | 0 | 0 | 15.1s |
| `COUNT_TRIG_RSB_CAT43` | 8,256 | 8,256 | 100.00% | 0 | 0 | 16.2s |
| `ELEM_D3D9_3C_V5` | 28,980 | 28,980 | 100.00% | 0 | 0 | 181.5s |
| `REVSLICE_ALL_PRE` | 108,896 | 108,896 | 100.00% | 0 | 0 | 56.3s |
| `REVSLICE_ALL_OMIT` | 74,866 | 74,866 | 100.00% | 0 | 0 | 114.9s |
| **TOTAL** | **229,254** | **229,254** | **100.0000%** | **0** | **0** | **476.7s** |

## Takeaways & Scope Boundaries
- Achieves **`100.0000%` exact `NO` (`0` SAT, `0` CAP)** across all `229,254` rules, closing `RS02 R1/R4` count-triggered reset (`T=3..8`), canonical `D3/D9` moves in `3-Class VOWELS_5`, and all `3,403` `REV_SLICE(a..b)` moves in both `PRE-STEP` and `OMIT_PREV`.
- `T >= 9`, non-`VOWELS_5` `D3/D9` `3-Class` partitions, non-canonical `REV_SLICE` in `3-Class`, and arbitrary unstructured `B` remain outside scope.
