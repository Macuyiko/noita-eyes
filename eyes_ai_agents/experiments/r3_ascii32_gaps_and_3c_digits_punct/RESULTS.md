# N1573 — ASCII-32 Programmer Encoding (`SP={0}, ORD=[33..58]`), All 56 Non-Adjacent Gaps (`G=2..57`), & Simple 3-Class `{Letters, Space, Punct(4)}` / `2M`-Cap `{Letters, Space, Digits(10)}` Closure

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`.
  - **Part 1 — ASCII-32 Programmer Encoding (`' '=0`, `'A'..'Z'=33..58`, `G=33`):** `ALL 3,577 B` (`Cat43 + NonCat237 + PRNG10` LuaJIT2.1/9 engines) in Plain (`K=27`, `32s [26..57]`) and `PRE-STEP`, plus `280 B` (`Cat43 + NonCat237`) in `OMIT_PREV` (`22s`) and Unbounded `max_wlen=0` (`32s`).
  - **Part 2 — All 56 Non-Adjacent `(SP={0}, ORD=[G..G+25])` Gaps (`G=2..57`):** All `43` catalog `B` x `32s [26..57]` (`77,056` rules).
  - **Part 3 — Simple 3-Class `{Letters, Space, Punct(4)}` (`K=31`, `<=2` punct in `H5+gapW`, zero `d=0,3,8` pinning, `cap=500k`) & `2M`-cap closure of `N1561`'s `3C_DIGITS_T8_S22` (`{Letters, Space, Digits(10)}`, `<=2` digits in `H5+gapW`, zero `d=0,3,8` pinning).**
- **Calibrations (`3/3` PASS):**
  - `[CALIB1 ASCII32 LJ42 Plain]`: `status=1`
  - `[CALIB2 ASCII32 FO PRESTEP]`: `status=1`
  - `[CALIB3 3C_PUNCT4 K31 FO  ]`: `status=1`

## Results (`1,276.6s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `ASCII32_ALL3577_PLAIN` | 114,464 | 114,464 | 100.00% | 0 | 0 | 358.7s |
| `ASCII32_ALL3577_PRE` | 114,464 | 114,464 | 100.00% | 0 | 0 | 395.5s |
| `ASCII32_280B_OMIT` | 6,160 | 6,160 | 100.00% | 0 | 0 | 41.5s |
| `ASCII32_280B_UNB0` | 8,960 | 8,960 | 100.00% | 0 | 0 | 0.2s |
| `GAP_2_57_CAT43_PLAIN` | 77,056 | 77,056 | 100.00% | 0 | 0 | 168.2s |
| `3C_PUNCT4_T8_K31` | 1,760 | 1,747 | 99.26% | 0 | 13 | 109.0s |
| `3C_DIGITS_T8_S22_2M` | 1,760 | 1,760 | 100.00% | 0 | 0 | 137.0s |
| **TOTAL** | **324,624** | **324,611** | **99.9960%** | **0** | **13** | **1,276.6s** |

## Takeaways & Scope Boundaries
- Closes `ASCII-32` (`ord(c) - 32` for `' '` and `'A'..'Z'`) `100.00%` (`244,048/244,048`) across all `3,577 B` (Plain & `PRE-STEP`) and `280 B` (`OMIT_PREV` & `UNB0`), plus all `56` non-adjacent `(SP={0}, ORD=[G..G+25])` gaps `G=2..57` (`77,056/77,056 = 100.00%`) on `CAT43`.
- Closes `100.00%` (`1,760/1,760`, `0` CAP) of `N1561`'s `3C_DIGITS_T8_S22` (`{Letters, Space, Digits(10)}`) and `99.26%` (`1,747/1,760`, `13` CAP) of `3C_PUNCT4_T8_K31` (`{Letters, Space, Punct(4)}`), both with zero `d=0,3,8` pinning.
- `13` `3C_PUNCT4` CAP rules remain `UNKNOWN`; `>2` digits/punct in `H5+gapW`, non-`CAT43` gaps `G!=33`, and arbitrary unstructured `B` remain outside scope.
