# N1541: Final Edge-Stride Gap Closer (`N1501` `28,476` PRNG `B`s) & `NONCAT237` on Finnish `K=29/30`, `K=37`, and `OMIT_PREV`

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Arbitrary-$P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1`, `no_adj=True`, `max_wlen=12`):
  - **Part 1 (`N1501_28476_EDGE6`, `cap=150k`):** Re-generates ALL `28,476` unique Noita/Finnish/Hermetic keyword-seeded PRNG `B` permutations from `N1501` (`PY_STR, PMB, PMF, MSVC12, MT19937, PY` x `{djb2, fnv1a, crc32, sdbm}`) x ALL `6` missing zero-repeat edge strides `{26, 27, 28, 55, 56, 57}` (`s=27=K`, `s=56=-27 mod 83`) = **`170,856` rules** (completing the entire `32`-stride zero-repeat band `[26..57]` across ALL `>55,000` structured/PRNG/keyword `B`s!).
  - **Part 2 (`NONCAT237` on `K=29/30/37` & `K=27 OMIT_PREV`, `cap=200k`):** ALL `237` non-catalog programmer & Noita-keyword `B`s (`N1525`) across:
    - `NONCAT237_K29_FIN` (Finnish `a..z + ä, ö`, `[29..54]`): `6,162` rules.
    - `NONCAT237_K30_FIN` (Finnish `a..z + å, ä, ö`, `[30..53]`): `5,688` rules.
    - `NONCAT237_K37_ALN` (`a..z + 0..9`, `[37..46]`): `2,370` rules.
    - `NONCAT237_K27_OMT` (`K=27 OMIT_PREV`, all `22` viable OMIT strides `[9..19] U [64..74]`): `5,214` rules.
- **Total:** `190,290` completely 0%-tested arbitrary-$P_0$ rules (`93.0s`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations
- `CALIB PY_NOITA s27 K27`: **`status=1`** (`nodes=266`, PASS)
- `CALIB RC4:noita s35 K30`: **`status=1`** (`nodes=777`, PASS)
- `CALIB OMIT PM:noita s13`: **`status=1`** (`nodes=1,154`, PASS)

## Results
| Family | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `N1501_28476_EDGE6` (`28,476 B` x `6` edge strides) | 170,856 | 170,856 (100.00%) | 0 | 0 | 60.2s |
| `NONCAT237_K29_FIN` (`237 B` x `26s`, Finnish `K=29`) | 6,162 | 6,162 (100.00%) | 0 | 0 | 4.8s |
| `NONCAT237_K30_FIN` (`237 B` x `24s`, Finnish `K=30`) | 5,688 | 5,688 (100.00%) | 0 | 0 | 4.4s |
| `NONCAT237_K37_ALN` (`237 B` x `10s`, `K=37`) | 2,370 | 2,370 (100.00%) | 0 | 0 | 4.6s |
| `NONCAT237_K27_OMT` (`237 B` x `22s`, `OMIT_PREV`) | 5,214 | 5,214 (100.00%) | 0 | 0 | 18.1s |
| **Total (`N1541`)** | **190,290** | **190,290 (100.0000%)** | **0** | **0** | **93.0s** |

## Scope Boundaries / Revisit Conditions
- `0` `CAP`s across all `190,290` tested arbitrary-$P_0$ rules (closes the final edge-stride gap on `N1501`'s `28,476` PRNG `B`s across all `32` zero-repeat strides `[26..57]`).
- Double-space, `K > 37`, strides outside tested bands, and arbitrary unstructured `B` remain outside scope.
