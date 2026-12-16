# N1580 — All `43/43` Catalog `B` x All `992` Uncoupled `(s0, s1)` in `3-Class VOWELS_5` (`34,720/34,720 = 100%`), All `789` Iterated Shuffle Powers `B^k` (`k=2..25`: `67,854/67,854 = 100%`), & `1,544` `RS02 E1` Single-Swap Perturbed `TOP8` Stacks (`98,816/98,816 = 100%`)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, `K=27`, `no_adj=True`, `max_wlen=12`.
  - **Part 1 — Complete All `43/43` Catalog `B` x All `992` Uncoupled Zero-Repeat `(s0, s1) in [26..57]^2 (s0 != s1)` in `3-Class VOWELS_5`:** Remaining `35` catalog `B`s (completing `N1577`'s `TOP8`) x `992` pairs = `34,720` rules (bracketed `d=0,3,8`, `cap=400k`).
  - **Part 2 — All `789` Fresh Iterated Shuffle Powers `B^k` (`k=2..25`, Pull & Scatter, incl. Tamariz 4-Faro `FARO_OUT^4`, `FARO_IN^4`, `MONGEAN^k`, `MILK^k`, `PILES^k`, `JOSEPHUS^k`):** Swept across `32s [26..57]` in Plain (`25,248`) & `PRE-STEP` (`25,248`), and `22` viable strides in `OMIT_PREV` (`17,358`, `cap=150k`).
  - **Part 3 — All `1,544` Unique `RS02 E1` Single-Swap Perturbed `TOP8` Stacks (`swap(0,i) o B`, `B o swap(0,i)`, `swap(i,82) o B`):** Swept across `32s [26..57]` in Plain (`49,408`) & `PRE-STEP` (`49,408`, `cap=150k`).
- **Calibrations (`3/3` PASS):**
  - `[CALIB1 UNCOUP (29,53) JOS2]`: `status=1`
  - `[CALIB2 FARO_OUT^4 Plain   ]`: `status=1`
  - `[CALIB3 SWAP o M0 PRE-STEP ]`: `status=1`

## Results (`1,514.9s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `UNCOUP_ZR_V5_REM35` | 34,720 | 34,720 | 100.00% | 0 | 0 | 864.6s |
| `BK_POW_PLAIN_32S` | 25,248 | 25,248 | 100.00% | 0 | 0 | 74.0s |
| `BK_POW_PRE_32S` | 25,248 | 25,248 | 100.00% | 0 | 0 | 81.4s |
| `BK_POW_OMIT_22S` | 17,358 | 17,358 | 100.00% | 0 | 0 | 190.9s |
| `PERT_SWAP_TOP8_PLAIN` | 49,408 | 49,408 | 100.00% | 0 | 0 | 107.5s |
| `PERT_SWAP_TOP8_PRE` | 49,408 | 49,408 | 100.00% | 0 | 0 | 116.8s |
| **TOTAL** | **201,390** | **201,390** | **100.0000%** | **0** | **0** | **1,514.9s** |

## Takeaways & Scope Boundaries
- Achieves **`100.0000%` exact `NO` (`0` SAT, `0` CAP)** across all `201,390` rules.
- Combined with `N1577` (`7,936/7,936`), **all `43/43` catalog `B`s x all `992` uncoupled zero-repeat `(s0, s1) in [26..57]^2 (s0 != s1)` (`42,656/42,656` rules) on `3-Class VOWELS_5` are `100.0000%` exact `NO` (`0` SAT, `0` CAP)**!
- Unbracketed `d=0,3,8`, `k >= 26` powers, arbitrary `swap(a,b)` perturbations with `a,b not in {0,82}`, and arbitrary unstructured `B` remain outside scope.
