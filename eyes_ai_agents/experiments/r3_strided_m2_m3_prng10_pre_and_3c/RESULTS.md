# N1584 — Strided / Interleaved Plaintext Slots `slot(p) = 2*p` & `3*p mod 83` (Where `s = +-1` is Strictly Zero-Repeat!) Across All `3,577 B`, `PRE-STEP`, & First-Ever `3-Class` (`188,986/188,986 = 100.0000%` NO, `0` CAP)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, `K=27`, `no_adj=True`, `max_wlen=12`. Extends `N1339` (`43` catalog `B` in `2-Class Plain`) to `ALL 3,577 B`, `PRE-STEP`, and `3-Class` on even (`M2: 2*p`) and mod-3 (`M3: 3*p`) interleaved slots where simple `R^{+1}` / `R^{-1}` deck rotations are strictly zero-repeat:
  - `M2_ALL3577_CORE_PLAIN` & `PRE`: `3,577 B` x `12` core zero-repeat strides (incl. `s = +-1`) = `42,924` each.
  - `M3_ALL3577_CORE_PLAIN` & `PRE`: `3,577 B` x `9` core zero-repeat strides (incl. `s = +-1, +-2`) = `32,193` each.
  - `M2_280B_ALLZR_PLAIN` & `PRE` (`31` exact zero-repeat strides) and `M3_280B_ALLZR_PLAIN` & `PRE` (`31` exact zero-repeat strides) across `280 B` (`Cat43 + NonCat237`): `8,680` each.
  - `M2_3C_*` (`576` each) & `M3_3C_*` (`432` each) across `V5`, `ALPH`, `EVEN`, `ETAO` x `TOP8 B` x `6 rels` (bracketed `d=0,3,8`, `cap=400k`): `4,032` rules.
- **Calibrations (`3/3` PASS):**
  - `[CALIB1 M2 s=1 LJ42 Plain ]`: `status=1`
  - `[CALIB2 M3 s=1 FO PRE-STEP]`: `status=1`
  - `[CALIB3 M2 3C V5 (1,3) FO ]`: `status=1`

## Results (`772.4s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `M2_ALL3577_CORE_PLAIN` | 42,924 | 42,924 | 100.00% | 0 | 0 | 133.4s |
| `M2_ALL3577_CORE_PRE` | 42,924 | 42,924 | 100.00% | 0 | 0 | 140.8s |
| `M3_ALL3577_CORE_PLAIN` | 32,193 | 32,193 | 100.00% | 0 | 0 | 97.9s |
| `M3_ALL3577_CORE_PRE` | 32,193 | 32,193 | 100.00% | 0 | 0 | 96.5s |
| `M2_280B_ALLZR_PLAIN` | 8,680 | 8,680 | 100.00% | 0 | 0 | 24.4s |
| `M2_280B_ALLZR_PRE` | 8,680 | 8,680 | 100.00% | 0 | 0 | 26.1s |
| `M3_280B_ALLZR_PLAIN` | 8,680 | 8,680 | 100.00% | 0 | 0 | 26.0s |
| `M3_280B_ALLZR_PRE` | 8,680 | 8,680 | 100.00% | 0 | 0 | 28.6s |
| `M2_3C_V5/ALPH/EVEN/ETAO` | 2,304 | 2,304 | 100.00% | 0 | 0 | 68.4s |
| `M3_3C_V5/ALPH/EVEN/ETAO` | 1,728 | 1,728 | 100.00% | 0 | 0 | 47.2s |
| **TOTAL** | **188,986** | **188,986** | **100.0000%** | **0** | **0** | **772.4s** |

## Takeaways & Scope Boundaries
- Achieves **`100.0000%` exact `NO` (`0` SAT, `0` CAP)** across all `188,986` interleaved `M2`/`M3` rules (Plain, `PRE-STEP`, and `3-Class`).
- Other multipliers `a >= 4` on `PRNG10`/`3-Class`, unbracketed `3-Class`, and arbitrary unstructured `B` remain outside scope.
