# N1589 — All `43/43` Catalog `B` x All `992` Uncoupled `(s0, s1)` on `ALPH_HALVES` (`34,717/34,720 = 99.99%` NO) & **`100.0000%` Zero-Bracketing (`ZERO d=0,3,8` Space Pinning!) `3-Class` Closure Across `TOP8 V5` & `TOP4 ALPH/EVEN/ETAO` (`3,360/3,360 = 100%` NO, `0` CAP)**

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, Plain `K=27`, `no_adj=True`, `max_wlen=12`.
  - **Part 1 — Complete All `43/43` Catalog `B` x All `992` Uncoupled Zero-Repeat `(s0, s1) in [26..57]^2 (s0 != s1)` on `ALPH_HALVES`:** Remaining `35` catalog `B`s (completing `N1577`'s `TOP8`: `7,936/7,936 = 100%` NO) x `992` pairs = `34,720` rules (bracketed `d=0,3,8`, `cap=400k`).
  - **Part 2 — `12M`-Cap Zero-Bracketing (`ZERO d=0,3,8` Space Pinning!) `3-Class` Closure:** Letters explicitly allowed at `d=0, 3, 8` across `TOP8 VOWELS_5` (`1,344`) and `TOP4 ALPH_HALVES` (`672`), `EVEN_ODD` (`672`), and `ETAOIN6` (`672`) x `6 rels` x `28s [29..54]U{27,56}` (`3,360` rules, `cap=12M`).
- **Calibrations (`2/2` PASS, incl. DUAL zero-bracketing proof):**
  - `[CALIB1 UNCOUP ALPH P2REV  ]`: `status=1`
  - `[CALIB2 DUAL UNBRACK V5 FO ]`: `unbrack=1, brack_ctrl=0` (letters planted at `d=0, 3, 8`!)

## Results (`2,904.2s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `UNCOUP_ZR_ALPH_REM35` | 34,720 | 34,717 | 99.99% | 0 | 3 | 1,127.8s |
| `UNBRACK_V5_T8_12M` | 1,344 | 1,344 | 100.00% | 0 | 0 | 544.3s |
| `UNBRACK_ALPH_T4_12M` | 672 | 672 | 100.00% | 0 | 0 | 335.4s |
| `UNBRACK_EVEN_T4_12M` | 672 | 672 | 100.00% | 0 | 0 | 247.3s |
| `UNBRACK_ETAO_T4_12M` | 672 | 672 | 100.00% | 0 | 0 | 583.3s |
| **TOTAL** | **38,080** | **38,077** | **99.9921%** | **0** | **3** | **2,904.2s** |

## Takeaways & Scope Boundaries
- **Closes `100.0000%` (`3,360/3,360`, `0` SAT, `0` CAP)** of all zero-bracketing (`ZERO d=0,3,8` space pinning!) `3-Class` rules across `TOP8 V5` and `TOP4 ALPH/EVEN/ETAO` — eliminating all `367` remaining `N1537` unbracketed CAPs!
- Combined with `N1577`, all `43/43` catalog `B`s x all `992` uncoupled `(s0, s1)` on `ALPH_HALVES` is `42,653/42,656` (`99.993%`, `3` CAP) exact `NO`.
- `3` `UNCOUP_ZR_ALPH` CAP rules remain `UNKNOWN`; unbracketed non-`TOP8`/`TOP4` `B`, uncoupled unbracketed `(s0, s1)`, and arbitrary unstructured `B` remain outside scope.
